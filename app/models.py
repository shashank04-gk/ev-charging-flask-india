from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="driver")  # 'driver' or 'operator'
    default_vehicle = db.Column(db.String(120), nullable=True, default="Tata Nexon.ev")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    bookings = db.relationship("Booking", back_populates="user", lazy=True)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_operator(self) -> bool:
        return self.role == "operator"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))


class Station(db.Model):
    __tablename__ = "stations"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False)
    city = db.Column(db.String(80), nullable=False, index=True)
    address = db.Column(db.String(240), nullable=False)
    operator_name = db.Column(db.String(120), nullable=False)
    connector_types = db.Column(db.String(200), nullable=False)  # Comma-separated e.g. "CCS2, Type 2"
    power_kw = db.Column(db.Float, nullable=False, index=True)
    price_per_kwh = db.Column(db.Float, nullable=False, index=True)
    total_chargers = db.Column(db.Integer, nullable=False)
    amenities = db.Column(db.String(240), nullable=False, default="")
    hours = db.Column(db.String(60), nullable=False, default="24/7")
    rating = db.Column(db.Float, nullable=False, default=4.5)

    bookings = db.relationship("Booking", back_populates="station", lazy=True)

    @property
    def connectors_list(self) -> list[str]:
        return [c.strip() for c in self.connector_types.split(",") if c.strip()]

    @property
    def amenities_list(self) -> list[str]:
        return [a.strip() for a in self.amenities.split(",") if a.strip()]


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    reference_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    driver_name = db.Column(db.String(120), nullable=False)
    driver_email = db.Column(db.String(160), nullable=False, index=True)
    vehicle_model = db.Column(db.String(120), nullable=False)
    connector_type = db.Column(db.String(50), nullable=False)

    booking_date = db.Column(db.String(10), nullable=False, index=True)  # YYYY-MM-DD
    start_time = db.Column(db.String(5), nullable=False)  # HH:MM
    end_time = db.Column(db.String(5), nullable=False)    # HH:MM
    duration_minutes = db.Column(db.Integer, nullable=False)

    status = db.Column(db.String(20), nullable=False, default="PENDING", index=True)
    operator_note = db.Column(db.String(255), nullable=False, default="")

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    station = db.relationship("Station", back_populates="bookings")
    user = db.relationship("User", back_populates="bookings")
