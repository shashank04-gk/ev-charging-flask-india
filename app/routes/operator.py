from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..forms import OperatorDecisionForm
from ..models import Booking, Station
from ..services import SlotConflictError, update_booking_decision
from ..extensions import db

operator_bp = Blueprint("operator", __name__, url_prefix="/operator")


def operator_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login", next=request.full_path))
        if not current_user.is_operator:
            flash("Station Operator access required. Sign in with an operator account.", "danger")
            return redirect(url_for("main.index"))
        return view(*args, **kwargs)

    return wrapped


@operator_bp.route("/")
@login_required
@operator_required
def dashboard():
    status_filter = request.args.get("status", "ALL").strip().upper()
    station_id = request.args.get("station_id", type=int)
    q = request.args.get("q", "").strip().lower()

    summary = {
        "total": Booking.query.count(),
        "pending": Booking.query.filter_by(status="PENDING").count(),
        "approved": Booking.query.filter_by(status="APPROVED").count(),
        "rejected": Booking.query.filter_by(status="REJECTED").count(),
    }

    query = Booking.query.join(Station)
    if status_filter in {"PENDING", "APPROVED", "REJECTED"}:
        query = query.filter(Booking.status == status_filter)
    if station_id:
        query = query.filter(Booking.station_id == station_id)
    if q:
        like_q = f"%{q}%"
        query = query.filter(
            db.or_(
                func.lower(Booking.reference_code).like(like_q),
                func.lower(Booking.driver_name).like(like_q),
                func.lower(Booking.driver_email).like(like_q),
                func.lower(Booking.vehicle_model).like(like_q),
                func.lower(Station.name).like(like_q),
                func.lower(Station.city).like(like_q),
            )
        )

    bookings = query.order_by(Booking.created_at.desc()).all()
    stations = Station.query.order_by(Station.city.asc(), Station.name.asc()).all()
    decision_form = OperatorDecisionForm()

    return render_template(
        "operator.html",
        bookings=bookings,
        stations=stations,
        summary=summary,
        status_filter=status_filter,
        station_id=station_id,
        q=q,
        decision_form=decision_form,
    )


@operator_bp.route("/bookings/<int:booking_id>/decision", methods=["POST"])
@login_required
@operator_required
def decide_booking(booking_id: int):
    booking = db.get_or_404(Booking, booking_id)
    form = OperatorDecisionForm()

    if form.validate_on_submit():
        try:
            updated = update_booking_decision(
                booking,
                action=form.action.data,
                operator_note=form.operator_note.data or "",
            )
            flash(
                f"Booking {updated.reference_code} ({updated.driver_name} at {updated.station.name}) "
                f"marked as {updated.status}.",
                "success" if updated.status == "APPROVED" else "warning",
            )
        except (SlotConflictError, ValueError) as exc:
            flash(str(exc), "danger")
    else:
        flash("Invalid decision submission.", "danger")

    return redirect(
        url_for(
            "operator.dashboard",
            status=request.args.get("status", "ALL"),
            station_id=request.args.get("station_id", ""),
            q=request.args.get("q", ""),
        )
    )
