from datetime import date, datetime
from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..extensions import db
from ..forms import BookingForm
from ..models import Booking, Station
from ..services import (
    SlotConflictError,
    build_hourly_availability,
    create_slot_booking,
    get_overlapping_bookings,
    get_station_metadata,
    minutes_to_time,
    parse_time_to_minutes,
    query_stations,
)

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    filters = {
        "q": request.args.get("q", "").strip(),
        "city": request.args.get("city", "").strip(),
        "connector": request.args.get("connector", "").strip(),
        "min_power": request.args.get("min_power", "").strip(),
        "max_price": request.args.get("max_price", "").strip(),
        "sort": request.args.get("sort", "rating_desc").strip(),
    }
    page = request.args.get("page", 1, type=int) or 1
    per_page = 6

    pagination = query_stations(filters, page=page, per_page=per_page)
    meta = get_station_metadata()

    active_filter_count = sum(
        1
        for k in ("q", "city", "connector", "min_power", "max_price")
        if filters.get(k)
    )

    def page_url(target_page: int) -> str:
        params = {k: v for k, v in filters.items() if v and not (k == "sort" and v == "rating_desc")}
        if target_page > 1:
            params["page"] = target_page
        return url_for("main.index", **params)

    return render_template(
        "index.html",
        stations=pagination.items,
        pagination=pagination,
        meta=meta,
        filters=filters,
        active_filter_count=active_filter_count,
        page_url=page_url,
    )


@main_bp.route("/stations/<int:station_id>", methods=["GET", "POST"])
def station_detail(station_id: int):
    station = db.get_or_404(Station, station_id)

    selected_date_str = request.args.get("date", "").strip()
    try:
        selected_date = (
            datetime.strptime(selected_date_str, "%Y-%m-%d").date()
            if selected_date_str
            else date.today()
        )
    except ValueError:
        selected_date = date.today()
    selected_date_iso = selected_date.isoformat()

    form = BookingForm()
    form.connector_type.choices = [(c, c) for c in station.connectors_list]

    if request.method == "GET":
        form.booking_date.data = selected_date
        form.start_time.data = request.args.get("start_time", "14:00")
        form.duration_minutes.data = request.args.get("duration", "60")
        if current_user.is_authenticated:
            form.driver_name.data = current_user.full_name
            form.driver_email.data = current_user.email
            if current_user.default_vehicle:
                form.vehicle_model.data = current_user.default_vehicle

    booking_refusal = None
    confirmed_booking = None

    if form.validate_on_submit():
        selected_date_iso = form.booking_date.data.isoformat()
        try:
            booking = create_slot_booking(
                station,
                driver_name=form.driver_name.data,
                driver_email=form.driver_email.data,
                vehicle_model=form.vehicle_model.data,
                connector_type=form.connector_type.data,
                booking_date=selected_date_iso,
                start_time=form.start_time.data,
                duration_minutes=int(form.duration_minutes.data),
                user_id=current_user.id if current_user.is_authenticated else None,
            )
            confirmed_booking = booking
            flash(
                f"Booking {booking.reference_code} submitted for {booking.start_time}–{booking.end_time} "
                f"on {booking.booking_date}. Current status: PENDING operator approval.",
                "success",
            )
        except SlotConflictError as exc:
            booking_refusal = str(exc)
            flash(booking_refusal, "danger")
        except ValueError as exc:
            flash(str(exc), "danger")

    hourly_slots = build_hourly_availability(station, selected_date_iso)
    existing_bookings = (
        Booking.query.filter(
            Booking.station_id == station.id,
            Booking.booking_date == selected_date_iso,
            Booking.status.in_(["PENDING", "APPROVED"]),
        )
        .order_by(Booking.start_time.asc())
        .all()
    )

    back_query = request.args.get("back", "")

    return render_template(
        "station_detail.html",
        station=station,
        form=form,
        selected_date=selected_date_iso,
        hourly_slots=hourly_slots,
        existing_bookings=existing_bookings,
        booking_refusal=booking_refusal,
        confirmed_booking=confirmed_booking,
        back_query=back_query,
    )


@main_bp.route("/api/stations/<int:station_id>/slot-check")
def slot_check_api(station_id: int):
    station = db.get_or_404(Station, station_id)
    booking_date = request.args.get("date", date.today().isoformat()).strip()
    start_time = request.args.get("start_time", "14:00").strip()
    duration = request.args.get("duration", 60, type=int) or 60

    try:
        start_mins = parse_time_to_minutes(start_time)
        end_mins = start_mins + duration
        if end_mins > 1440:
            return jsonify({"valid": False, "message": "Slot cannot extend past midnight."}), 400
        end_time = minutes_to_time(end_mins)
    except ValueError:
        return jsonify({"valid": False, "message": "Invalid time window."}), 400

    overlapping = get_overlapping_bookings(station.id, booking_date, start_time, end_time)
    booked = len(overlapping)
    free = max(station.total_chargers - booked, 0)
    return jsonify(
        {
            "valid": True,
            "date": booking_date,
            "start_time": start_time,
            "end_time": end_time,
            "booked_chargers": booked,
            "free_chargers": free,
            "total_chargers": station.total_chargers,
            "is_full": free == 0,
        }
    )


@main_bp.route("/my-bookings")
@login_required
def my_bookings():
    status_filter = request.args.get("status", "ALL").strip().upper()
    q = request.args.get("q", "").strip().lower()

    query = Booking.query.join(Station).filter(
        db.or_(
            Booking.user_id == current_user.id,
            func.lower(Booking.driver_email) == current_user.email.lower(),
        )
    )

    if status_filter in {"PENDING", "APPROVED", "REJECTED"}:
        query = query.filter(Booking.status == status_filter)

    if q:
        like_q = f"%{q}%"
        query = query.filter(
            db.or_(
                func.lower(Booking.reference_code).like(like_q),
                func.lower(Station.name).like(like_q),
                func.lower(Station.city).like(like_q),
                func.lower(Booking.vehicle_model).like(like_q),
            )
        )

    bookings = query.order_by(Booking.created_at.desc()).all()
    return render_template(
        "my_bookings.html",
        bookings=bookings,
        status_filter=status_filter,
        q=q,
    )
