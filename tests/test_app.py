from datetime import date
import pytest

from app import create_app
from app.models import Booking, Station


@pytest.fixture()
def app(tmp_path):
    db_path = tmp_path / "test_ev_portal.db"
    flask_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
            "WTF_CSRF_ENABLED": False,  # Tested separately; allows clean form POSTs in functional tests
        }
    )
    yield flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_seeded_stations_and_pagination(app, client):
    with app.app_context():
        total = Station.query.count()
        assert total >= 30
        assert total == 36

    res_p1 = client.get("/?page=1")
    assert res_p1.status_code == 200
    html_p1 = res_p1.get_data(as_text=True)
    assert "Showing <strong>1–6</strong> of <strong>36</strong> stations" in html_p1
    assert "Page <strong>1</strong> of <strong>6</strong>" in html_p1

    res_p2 = client.get("/?page=2")
    assert res_p2.status_code == 200
    html_p2 = res_p2.get_data(as_text=True)
    assert "Showing <strong>7–12</strong> of <strong>36</strong> stations" in html_p2
    assert html_p1 != html_p2


def test_url_filters_and_link_preservation(client):
    res = client.get("/?city=Bengaluru&connector=CCS2&min_power=60&max_price=21")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "Indiranagar 100ft Rd SuperHub" in html
    assert "Electronic City Phase 1 Express" in html
    assert "Koramangala Sony Signal Fast Hub" in html
    assert "4 filter(s) preserved in URL" in html
    # Selected options remain selected in the rendered HTML on refresh
    assert '<option value="Bengaluru" selected>Bengaluru</option>' in html
    assert '<option value="CCS2" selected>CCS2</option>' in html
    assert '<option value="60" selected>60 kW+ (Highway DC)</option>' in html
    assert '<option value="21" selected>Up to ₹21 / kWh</option>' in html


def test_booking_refusal_when_all_chargers_booked_and_valid_booking(app, client):
    with app.app_context():
        stn02 = Station.query.filter_by(code="stn-02").first()
        assert stn02 is not None
        assert stn02.total_chargers == 2
        before_count = Booking.query.count()

    today_str = date.today().isoformat()

    # stn-02 already has 2 active bookings 14:00-15:00 today -> 14:30-15:30 overlaps and must be refused
    refusal_res = client.post(
        f"/stations/{stn02.id}?date={today_str}",
        data={
            "driver_name": "Siddharth Rao",
            "driver_email": "siddharth@example.in",
            "vehicle_model": "Tata Nexon.ev Empowered+",
            "connector_type": "CCS2",
            "booking_date": today_str,
            "start_time": "14:30",
            "duration_minutes": "60",
        },
        follow_redirects=True,
    )
    assert refusal_res.status_code == 200
    refusal_html = refusal_res.get_data(as_text=True)
    assert "Booking Refused:" in refusal_html
    assert "All 2 chargers at Koramangala Sony Signal Fast Hub are already booked" in refusal_html

    with app.app_context():
        assert Booking.query.count() == before_count

    # Booking 15:00-16:00 (adjacent, non-overlapping) succeeds
    ok_res = client.post(
        f"/stations/{stn02.id}?date={today_str}",
        data={
            "driver_name": "Siddharth Rao",
            "driver_email": "siddharth@example.in",
            "vehicle_model": "Tata Nexon.ev Empowered+",
            "connector_type": "CCS2",
            "booking_date": today_str,
            "start_time": "15:00",
            "duration_minutes": "60",
        },
        follow_redirects=True,
    )
    assert ok_res.status_code == 200
    ok_html = ok_res.get_data(as_text=True)
    assert "Booking Submitted" in ok_html
    assert "PENDING" in ok_html

    with app.app_context():
        assert Booking.query.count() == before_count + 1


def test_flask_login_roles_and_operator_reject_frees_slot(app, client):
    # Unauthenticated user redirected to /login when accessing /operator/
    unauth = client.get("/operator/", follow_redirects=False)
    assert unauth.status_code == 302
    assert "/login" in unauth.headers["Location"]

    # Sign in as driver -> blocked from /operator/
    driver_login = client.post(
        "/login",
        data={"email": "driver@voltslot.in", "password": "driver123"},
        follow_redirects=True,
    )
    assert driver_login.status_code == 200
    assert "Aarav Sharma" in driver_login.get_data(as_text=True)

    driver_op_attempt = client.get("/operator/", follow_redirects=True)
    assert "Station Operator access required" in driver_op_attempt.get_data(as_text=True)

    my_bookings_res = client.get("/my-bookings")
    assert my_bookings_res.status_code == 200
    assert "BK-1001" in my_bookings_res.get_data(as_text=True)

    # Logout and sign in as operator
    client.post("/logout", follow_redirects=True)
    op_login = client.post(
        "/login",
        data={"email": "operator@voltslot.in", "password": "operator123"},
        follow_redirects=True,
    )
    assert op_login.status_code == 200
    assert "Station Operator Portal" in op_login.get_data(as_text=True)

    # Operator rejects BK-1002 at stn-02 (14:00-15:00)
    with app.app_context():
        bk1002 = Booking.query.filter_by(reference_code="BK-1002").first()
        stn02 = Station.query.filter_by(code="stn-02").first()
        assert bk1002 is not None

    reject_res = client.post(
        f"/operator/bookings/{bk1002.id}/decision",
        data={"action": "REJECTED", "operator_note": "Driver cancelled via phone"},
        follow_redirects=True,
    )
    assert reject_res.status_code == 200
    assert "marked as REJECTED" in reject_res.get_data(as_text=True)

    # Now 14:00-15:00 has 1/2 chargers free, so a new booking succeeds
    today_str = date.today().isoformat()
    retry_res = client.post(
        f"/stations/{stn02.id}?date={today_str}",
        data={
            "driver_name": "Neha Verma",
            "driver_email": "neha@example.in",
            "vehicle_model": "MG Windsor EV",
            "connector_type": "CCS2",
            "booking_date": today_str,
            "start_time": "14:00",
            "duration_minutes": "60",
        },
        follow_redirects=True,
    )
    assert retry_res.status_code == 200
    assert "Booking Submitted" in retry_res.get_data(as_text=True)


def test_driver_registration_and_csrf_enabled(tmp_path):
    db_path = tmp_path / "csrf_test.db"
    csrf_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
            "WTF_CSRF_ENABLED": True,
        }
    )
    c = csrf_app.test_client()

    # Posting without CSRF token fails with 400 when WTF_CSRF_ENABLED=True
    bad_post = c.post(
        "/login",
        data={"email": "driver@voltslot.in", "password": "driver123"},
    )
    assert bad_post.status_code == 400

    # Registration flow with CSRF disabled on a fresh app verifies User creation in SQLite
    reg_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'reg.db'}",
            "WTF_CSRF_ENABLED": False,
        }
    )
    rc = reg_app.test_client()
    reg_res = rc.post(
        "/register",
        data={
            "full_name": "Kiran Deshpande",
            "email": "kiran@example.in",
            "default_vehicle": "Mahindra BE 6",
            "password": "securepass123",
        },
        follow_redirects=True,
    )
    assert reg_res.status_code == 200
    assert "Driver account created!" in reg_res.get_data(as_text=True)
