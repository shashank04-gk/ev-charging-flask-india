from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    EmailField,
    HiddenField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Email, Length


START_TIME_CHOICES = [
    (f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}")
    for h in range(6, 23)
    for m in (0, 30)
]

DURATION_CHOICES = [
    ("30", "30 minutes"),
    ("60", "60 minutes"),
    ("90", "90 minutes"),
    ("120", "120 minutes"),
]


class LoginForm(FlaskForm):
    email = EmailField("Email Address", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = EmailField("Email Address", validators=[DataRequired(), Email()])
    default_vehicle = StringField(
        "EV Car Model (e.g. Tata Nexon.ev, MG Windsor EV)",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    submit = SubmitField("Create Driver Account")


class BookingForm(FlaskForm):
    driver_name = StringField("Driver Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    driver_email = EmailField("Driver Email", validators=[DataRequired(), Email()])
    vehicle_model = StringField("Indian EV Model", validators=[DataRequired(), Length(min=2, max=120)])
    connector_type = SelectField("Connector Type", validators=[DataRequired()], choices=[])
    booking_date = DateField("Charging Date", format="%Y-%m-%d", validators=[DataRequired()])
    start_time = SelectField("Start Time", validators=[DataRequired()], choices=START_TIME_CHOICES)
    duration_minutes = SelectField("Duration", validators=[DataRequired()], choices=DURATION_CHOICES)
    submit = SubmitField("Request Charging Slot")


class OperatorDecisionForm(FlaskForm):
    action = HiddenField("Action", validators=[DataRequired()])
    operator_note = TextAreaField("Operator Note (Optional)", validators=[Length(max=255)])
    submit = SubmitField("Confirm Decision")
