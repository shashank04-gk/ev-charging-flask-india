from __future__ import annotations

from sqlalchemy import func
from .extensions import db
from .models import Booking, Station

ACTIVE_STATUSES = {"PENDING", "APPROVED"}


class SlotConflictError(Exception):
    """Raised when all chargers at a station are booked for the requested window."""


def parse_time_to_minutes(time_str: str) -> int:
    parts = time_str.strip().split(":")
    if len(parts) != 2:
        raise ValueError("Invalid time format")
    hours, minutes = int(parts[0]), int(parts[1])
    if hours == 24 and minutes == 0:
        return 1440
    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        raise ValueError("Time out of range")
    return hours * 60 + minutes


def minutes_to_time(total_minutes: int) -> str:
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def intervals_overlap(start_a: int, end_a: int, start_b: int, end_b: int) -> bool:
    return start_a < end_b and start_b < end_a


def get_station_metadata() -> dict:
    stations = Station.query.all()
    cities = sorted({s.city for s in stations})
    connectors = sorted({c for s in stations for c in s.connectors_list})
    return {
        "total_stations": len(stations),
        "cities": cities,
        "connectors": connectors,
    }


def query_stations(filters: dict, page: int = 1, per_page: int = 6):
    query = Station.query

    q = (filters.get("q") or "").strip().lower()
    if q:
        like_pattern = f"%{q}%"
        query = query.filter(
            db.or_(
                func.lower(Station.name).like(like_pattern),
                func.lower(Station.city).like(like_pattern),
                func.lower(Station.address).like(like_pattern),
                func.lower(Station.operator_name).like(like_pattern),
            )
        )

    city = (filters.get("city") or "").strip()
    if city:
        query = query.filter(func.lower(Station.city) == city.lower())

    connector = (filters.get("connector") or "").strip()
    if connector:
        # Filter in SQLite safely; also verify exact connector token match below if needed
        query = query.filter(func.lower(Station.connector_types).like(f"%{connector.lower()}%"))

    min_power = filters.get("min_power")
    if min_power not in (None, ""):
        try:
            query = query.filter(Station.power_kw >= float(min_power))
        except ValueError:
            pass

    max_price = filters.get("max_price")
    if max_price not in (None, ""):
        try:
            query = query.filter(Station.price_per_kwh <= float(max_price))
        except ValueError:
            pass

    sort = filters.get("sort") or "rating_desc"
    if sort == "price_asc":
        query = query.order_by(Station.price_per_kwh.asc(), Station.power_kw.desc())
    elif sort == "power_desc":
        query = query.order_by(Station.power_kw.desc(), Station.price_per_kwh.asc())
    elif sort == "name_asc":
        query = query.order_by(Station.name.asc())
    else:
        query = query.order_by(Station.rating.desc(), Station.power_kw.desc())

    # Exact connector verification (e.g. avoid substring collision if connector names share prefix)
    if connector:
        matching_ids = [
            s.id
            for s in query.all()
            if any(c.lower() == connector.lower() for c in s.connectors_list)
        ]
        if not matching_ids:
            query = Station.query.filter(Station.id == -1)
        else:
            # Preserve sorted order by keeping id filter with same order_by
            query = query.filter(Station.id.in_(matching_ids))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return pagination


def get_overlapping_bookings(
    station_id: int,
    booking_date: str,
    start_time: str,
    end_time: str,
    exclude_booking_id: int | None = None,
) -> list[Booking]:
    req_start = parse_time_to_minutes(start_time)
    req_end = parse_time_to_minutes(end_time)

    candidates = Booking.query.filter(
        Booking.station_id == station_id,
        Booking.booking_date == booking_date,
        Booking.status.in_(ACTIVE_STATUSES),
    ).all()

    overlapping = []
    for b in candidates:
        if exclude_booking_id is not None and b.id == exclude_booking_id:
            continue
        b_start = parse_time_to_minutes(b.start_time)
        b_end = parse_time_to_minutes(b.end_time)
        if intervals_overlap(req_start, req_end, b_start, b_end):
            overlapping.append(b)
    return overlapping


def build_hourly_availability(station: Station, booking_date: str) -> list[dict]:
    slots = []
    for hour in range(6, 22):
        start_time = minutes_to_time(hour * 60)
        end_time = minutes_to_time((hour + 1) * 60)
        booked = len(get_overlapping_bookings(station.id, booking_date, start_time, end_time))
        free = max(station.total_chargers - booked, 0)
        slots.append(
            {
                "start_time": start_time,
                "end_time": end_time,
                "booked_count": booked,
                "available_chargers": free,
                "total_chargers": station.total_chargers,
                "is_full": free == 0,
            }
        )
    return slots


def _next_booking_reference() -> str:
    last = Booking.query.order_by(Booking.id.desc()).first()
    next_num = 1001 if last is None else 1000 + last.id + 1
    while Booking.query.filter_by(reference_code=f"BK-{next_num}").first() is not None:
        next_num += 1
    return f"BK-{next_num}"


def create_slot_booking(
    station: Station,
    *,
    driver_name: str,
    driver_email: str,
    vehicle_model: str,
    connector_type: str,
    booking_date: str,
    start_time: str,
    duration_minutes: int,
    user_id: int | None = None,
) -> Booking:
    if connector_type not in station.connectors_list:
        raise ValueError(
            f"Connector '{connector_type}' is not supported at {station.name}. "
            f"Available: {', '.join(station.connectors_list)}."
        )

    start_mins = parse_time_to_minutes(start_time)
    end_mins = start_mins + int(duration_minutes)
    if end_mins > 1440:
        raise ValueError("Booking time slot cannot extend past midnight (24:00).")

    end_time = minutes_to_time(end_mins)
    overlapping = get_overlapping_bookings(station.id, booking_date, start_time, end_time)
    if len(overlapping) >= station.total_chargers:
        plural = "charger" if station.total_chargers == 1 else "chargers"
        raise SlotConflictError(
            f"All {station.total_chargers} {plural} at {station.name} are already booked "
            f"for {start_time}–{end_time} on {booking_date}. Please choose another time slot or station."
        )

    booking = Booking(
        reference_code=_next_booking_reference(),
        station_id=station.id,
        user_id=user_id,
        driver_name=driver_name.strip(),
        driver_email=driver_email.strip().lower(),
        vehicle_model=vehicle_model.strip(),
        connector_type=connector_type,
        booking_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        duration_minutes=int(duration_minutes),
        status="PENDING",
        operator_note="",
    )
    db.session.add(booking)
    db.session.commit()
    return booking


def update_booking_decision(booking: Booking, action: str, operator_note: str = "") -> Booking:
    action = action.strip().upper()
    if action not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED.")

    if action == "APPROVED" and booking.status not in ACTIVE_STATUSES:
        overlapping = get_overlapping_bookings(
            booking.station_id,
            booking.booking_date,
            booking.start_time,
            booking.end_time,
            exclude_booking_id=booking.id,
        )
        if len(overlapping) >= booking.station.total_chargers:
            raise SlotConflictError(
                f"Cannot re-approve {booking.reference_code}: all {booking.station.total_chargers} "
                f"charger(s) at {booking.station.name} are now booked for "
                f"{booking.start_time}–{booking.end_time} on {booking.booking_date}."
            )

    booking.status = action
    booking.operator_note = (operator_note or "").strip()
    db.session.commit()
    return booking
