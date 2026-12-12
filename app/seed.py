from datetime import date
from .extensions import db
from .models import Booking, Station, User

INDIAN_STATIONS = [
    ("stn-01", "Indiranagar 100ft Rd SuperHub", "Bengaluru", "100 Feet Road, HAL 2nd Stage, Indiranagar, Bengaluru, KA", "Tata Power EZ Charge", "CCS2, Type 2", 120.0, 19.5, 6, "24/7 Access, Wi-Fi, Cafe, Restrooms", "24/7", 4.8),
    ("stn-02", "Koramangala Sony Signal Fast Hub", "Bengaluru", "80 Feet Road, 4th Block, Koramangala, Bengaluru, KA", "Zeon Charging", "CCS2, CHAdeMO", 60.0, 18.0, 2, "24/7 Access, Covered Parking, Security", "24/7", 4.6),
    ("stn-03", "Whitefield ITPL Metro AC Point", "Bengaluru", "ITPL Main Road, Pattandur Agrahara, Whitefield, Bengaluru, KA", "Statiq", "Type 2, Bharat AC-001", 22.0, 12.5, 4, "Metro Access, Restrooms", "06:00 - 23:00", 4.4),
    ("stn-04", "Electronic City Phase 1 Express", "Bengaluru", "Hosur Road, Electronic City Phase 1, Bengaluru, KA", "Jio-bp Pulse", "CCS2, Type 2, Bharat DC-001", 150.0, 21.0, 8, "24/7 Access, Lounge, Wi-Fi, Cafe", "24/7", 4.9),
    ("stn-05", "MG Road Plaza Community Bay", "Bengaluru", "Church Street Cross, MG Road, Bengaluru, KA", "Ather Grid", "Type 2, CCS2", 30.0, 15.5, 2, "Cafe, Restrooms", "06:00 - 23:00", 4.5),
    ("stn-06", "Hebbal Airport Highway Charger", "Bengaluru", "Bellary Road, Near Hebbal Flyover, Bengaluru, KA", "ChargeZone", "CCS2, Type 2", 120.0, 19.0, 4, "24/7 Access, Covered Parking, Wi-Fi", "24/7", 4.7),
    ("stn-07", "BKC Maker Maxity HyperCharge", "Mumbai", "G Block, Bandra Kurla Complex, Mumbai, MH", "Jio-bp Pulse", "CCS2, Type 2", 180.0, 22.5, 6, "24/7 Access, Cafe, Wi-Fi, Lounge", "24/7", 4.9),
    ("stn-08", "Lower Parel Phoenix EV Hub", "Mumbai", "Senapati Bapat Marg, Lower Parel, Mumbai, MH", "Tata Power EZ Charge", "CCS2, Type 2", 60.0, 18.5, 4, "Shopping, Restrooms, Covered Parking", "24/7", 4.7),
    ("stn-09", "Powai Hiranandani AC Bay", "Mumbai", "Central Avenue, Hiranandani Gardens, Powai, Mumbai, MH", "Statiq", "Type 2, Bharat AC-001", 7.4, 11.5, 3, "Park Access, Restrooms", "06:00 - 22:30", 4.4),
    ("stn-10", "Andheri West Link Road Depot", "Mumbai", "New Link Road, Andheri West, Mumbai, MH", "Zeon Charging", "CCS2, Bharat DC-001", 50.0, 17.0, 2, "24/7 Access, Cafe", "24/7", 4.5),
    ("stn-11", "Nariman Point Marine Drive Hub", "Mumbai", "Barrister Rajni Patel Marg, Nariman Point, Mumbai, MH", "ChargeZone", "CCS2, Type 2, CHAdeMO", 120.0, 21.5, 5, "24/7 Access, Security, Restrooms", "24/7", 4.6),
    ("stn-12", "Thane Ghodbunder Express Point", "Mumbai", "Ghodbunder Road, Kapurbawdi, Thane West, MH", "Tata Power EZ Charge", "CCS2, Type 2", 60.0, 16.5, 2, "24/7 Access, Cafe", "24/7", 4.6),
    ("stn-13", "Connaught Place Outer Circle Hub", "Delhi NCR", "Outer Circle, Block H, Connaught Place, New Delhi, DL", "Tata Power EZ Charge", "CCS2, Type 2", 120.0, 18.0, 6, "24/7 Access, Covered Parking, Wi-Fi", "24/7", 4.8),
    ("stn-14", "CyberHub Gurugram FastBay", "Delhi NCR", "DLF Cyber City, Phase 2, Gurugram, HR", "Jio-bp Pulse", "CCS2, Type 2", 180.0, 20.5, 8, "24/7 Access, Shopping, Lounge, Wi-Fi", "24/7", 4.9),
    ("stn-15", "Noida Sector 18 Metro Charge", "Delhi NCR", "DND Flyway Link, Sector 18, Noida, UP", "Statiq", "CCS2, Bharat DC-001", 50.0, 15.0, 3, "Metro Access, Restrooms", "05:30 - 23:30", 4.4),
    ("stn-16", "Saket Select Citywalk AC Point", "Delhi NCR", "Press Enclave Marg, Saket District Centre, New Delhi, DL", "Statiq", "Type 2, Bharat AC-001", 7.4, 10.5, 4, "Covered Parking, Shopping, Restrooms", "07:00 - 23:00", 4.3),
    ("stn-17", "Vasant Kunj Ambience Rapid", "Delhi NCR", "Nelson Mandela Marg, Vasant Kunj, New Delhi, DL", "ChargeZone", "CCS2, Type 2", 120.0, 19.0, 4, "24/7 Access, Cafe, Security", "24/7", 4.7),
    ("stn-18", "Dwarka Sector 21 Transit EV", "Delhi NCR", "Metro Station Complex, Sector 21, Dwarka, New Delhi, DL", "Tata Power EZ Charge", "CCS2, Bharat DC-001", 30.0, 13.5, 2, "Metro Access, Restrooms", "24/7", 4.5),
    ("stn-19", "HITEC City Mindspace UltraFast", "Hyderabad", "Mindspace IT Park Road, Madhapur, Hyderabad, TS", "Jio-bp Pulse", "CCS2, Type 2", 180.0, 20.0, 6, "24/7 Access, Covered Parking, Lounge, Wi-Fi", "24/7", 4.9),
    ("stn-20", "Gachibowli Financial Dist Hub", "Hyderabad", "ISB Road, Financial District, Gachibowli, Hyderabad, TS", "Zeon Charging", "CCS2, Type 2", 120.0, 18.0, 4, "24/7 Access, Restrooms, Cafe", "24/7", 4.7),
    ("stn-21", "Banjara Hills Road 12 AC Bay", "Hyderabad", "Road No. 12, Banjara Hills, Hyderabad, TS", "Statiq", "Type 2, Bharat AC-001", 22.0, 12.0, 4, "Covered Parking, Security", "06:00 - 23:00", 4.3),
    ("stn-22", "RGIA Shamshabad Airport Plaza", "Hyderabad", "Airport Approach Road, Shamshabad, Hyderabad, TS", "ChargeZone", "CCS2, CHAdeMO", 150.0, 22.0, 6, "24/7 Access, Restrooms, Wi-Fi, Cafe", "24/7", 4.8),
    ("stn-23", "Jubilee Hills Road 36 Curbside", "Hyderabad", "Road No. 36, Jubilee Hills, Hyderabad, TS", "Tata Power EZ Charge", "CCS2, Type 2", 60.0, 17.5, 1, "24/7 Access, Cafe", "24/7", 4.4),
    ("stn-24", "Secunderabad Tank Bund Plug", "Hyderabad", "RP Road, Near Tank Bund, Secunderabad, TS", "Statiq", "Type 2, Bharat DC-001", 30.0, 14.0, 3, "Park Access, Restrooms", "06:00 - 22:30", 4.4),
    ("stn-25", "Hinjewadi Phase 2 Tech SuperHub", "Pune", "Rajiv Gandhi Infotech Park, Phase 2, Hinjewadi, Pune, MH", "Tata Power EZ Charge", "CCS2, Type 2", 120.0, 18.5, 5, "24/7 Access, Covered Parking, Wi-Fi", "24/7", 4.8),
    ("stn-26", "Koregaon Park Lane 7 FastCharge", "Pune", "Lane 7, Koregaon Park, Pune, MH", "Zeon Charging", "CCS2, Type 2", 60.0, 17.5, 4, "24/7 Access, Cafe, Restrooms", "24/7", 4.7),
    ("stn-27", "Baner High Street AC Terrace", "Pune", "Balewadi High Street, Baner, Pune, MH", "Statiq", "Type 2, Bharat AC-001", 15.0, 12.0, 4, "Cafe, Restrooms", "06:00 - 23:00", 4.4),
    ("stn-28", "Mumbai-Pune Expressway Wakad", "Pune", "Mumbai-Bengaluru Bypass, Wakad, Pune, MH", "ChargeZone", "CCS2, CHAdeMO, Type 2", 180.0, 23.0, 8, "24/7 Access, Lounge, Restrooms, Cafe", "24/7", 4.9),
    ("stn-29", "Viman Nagar Phoenix EV Bay", "Pune", "Nagar Road, Viman Nagar, Pune, MH", "Jio-bp Pulse", "CCS2, Type 2", 60.0, 16.5, 2, "Shopping, Wi-Fi, Cafe", "24/7", 4.6),
    ("stn-30", "Shivajinagar Metro Plaza Charge", "Pune", "JM Road, Shivajinagar, Pune, MH", "Tata Power EZ Charge", "Type 2, Bharat DC-001", 30.0, 14.5, 3, "Covered Parking, Restrooms", "06:00 - 23:00", 4.5),
    ("stn-31", "OMR Tidel Park Express Hub", "Chennai", "Rajiv Gandhi Salai (OMR), Taramani, Chennai, TN", "Zeon Charging", "CCS2, Type 2", 120.0, 18.0, 6, "24/7 Access, Cafe, Restrooms, Wi-Fi", "24/7", 4.8),
    ("stn-32", "Anna Nagar 2nd Ave FastPoint", "Chennai", "2nd Avenue, Anna Nagar West, Chennai, TN", "Tata Power EZ Charge", "CCS2, Type 2", 60.0, 16.5, 2, "24/7 Access, Cafe", "24/7", 4.6),
    ("stn-33", "Guindy Kathipara Transit EV", "Chennai", "GST Road, Near Kathipara Flyover, Guindy, Chennai, TN", "Statiq", "Type 2, Bharat DC-001", 50.0, 15.0, 2, "Metro Access, Restrooms", "05:30 - 23:30", 4.5),
    ("stn-34", "ECR Besant Nagar Solar FastBay", "Chennai", "Sardar Patel Road, Adyar, Chennai, TN", "ChargeZone", "CCS2, Type 2", 150.0, 21.0, 6, "Covered Parking, Cafe, Lounge", "24/7", 4.9),
    ("stn-35", "Velachery Grand Mall AC Point", "Chennai", "100 Feet Bypass Road, Velachery, Chennai, TN", "Ather Grid", "Type 2, Bharat AC-001", 7.4, 11.0, 3, "Shopping, Restrooms", "07:00 - 22:30", 4.4),
    ("stn-36", "T. Nagar Usman Rd QuickCharge", "Chennai", "North Usman Road, T. Nagar, Chennai, TN", "Jio-bp Pulse", "CCS2, Type 2", 60.0, 17.5, 4, "24/7 Access, Security, Shopping", "24/7", 4.7),
]


def seed_database() -> None:
    if Station.query.first() is not None:
        return

    driver = User(
        full_name="Aarav Sharma",
        email="driver@voltslot.in",
        role="driver",
        default_vehicle="Tata Nexon.ev Empowered+",
    )
    driver.set_password("driver123")

    operator = User(
        full_name="Kavita Nair (Station Ops)",
        email="operator@voltslot.in",
        role="operator",
        default_vehicle="Operator Admin",
    )
    operator.set_password("operator123")

    db.session.add_all([driver, operator])
    db.session.flush()

    stations_by_code = {}
    for row in INDIAN_STATIONS:
        (
            code,
            name,
            city,
            address,
            operator_name,
            connector_types,
            power_kw,
            price_per_kwh,
            total_chargers,
            amenities,
            hours,
            rating,
        ) = row
        stn = Station(
            code=code,
            name=name,
            city=city,
            address=address,
            operator_name=operator_name,
            connector_types=connector_types,
            power_kw=power_kw,
            price_per_kwh=price_per_kwh,
            total_chargers=total_chargers,
            amenities=amenities,
            hours=hours,
            rating=rating,
        )
        db.session.add(stn)
        stations_by_code[code] = stn

    db.session.flush()

    today_str = date.today().isoformat()
    sample_bookings = [
        # stn-02 has 2 chargers -> both occupied 14:00-15:00 today for full-capacity demo
        Booking(
            reference_code="BK-1001",
            station_id=stations_by_code["stn-02"].id,
            user_id=driver.id,
            driver_name="Aarav Sharma",
            driver_email="driver@voltslot.in",
            vehicle_model="Tata Nexon.ev Empowered+",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="14:00",
            end_time="15:00",
            duration_minutes=60,
            status="APPROVED",
            operator_note="Bay 1 assigned",
        ),
        Booking(
            reference_code="BK-1002",
            station_id=stations_by_code["stn-02"].id,
            driver_name="Rohan Kulkarni",
            driver_email="rohan.kulkarni@example.in",
            vehicle_model="MG Windsor EV",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="14:00",
            end_time="15:00",
            duration_minutes=60,
            status="PENDING",
            operator_note="",
        ),
        Booking(
            reference_code="BK-1003",
            station_id=stations_by_code["stn-01"].id,
            driver_name="Priya Nair",
            driver_email="priya.nair@example.in",
            vehicle_model="Mahindra BE 6",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="11:00",
            end_time="12:00",
            duration_minutes=60,
            status="PENDING",
            operator_note="",
        ),
        Booking(
            reference_code="BK-1004",
            station_id=stations_by_code["stn-07"].id,
            driver_name="Vikramaditya Deshmukh",
            driver_email="vikram.d@example.in",
            vehicle_model="Tata Curvv.ev",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="15:00",
            end_time="16:30",
            duration_minutes=90,
            status="PENDING",
            operator_note="",
        ),
        Booking(
            reference_code="BK-1005",
            station_id=stations_by_code["stn-13"].id,
            driver_name="Meera Kapoor",
            driver_email="meera.kapoor@example.in",
            vehicle_model="Hyundai Creta Electric",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="09:30",
            end_time="10:30",
            duration_minutes=60,
            status="APPROVED",
            operator_note="Confirmed for DC fast bay",
        ),
        Booking(
            reference_code="BK-1006",
            station_id=stations_by_code["stn-23"].id,
            driver_name="Karthik Reddy",
            driver_email="karthik.reddy@example.in",
            vehicle_model="BYD Atto 3",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="16:00",
            end_time="17:00",
            duration_minutes=60,
            status="APPROVED",
            operator_note="Single curbside unit reserved",
        ),
        Booking(
            reference_code="BK-1007",
            station_id=stations_by_code["stn-25"].id,
            driver_name="Sneha Joshi",
            driver_email="sneha.joshi@example.in",
            vehicle_model="Mahindra XUV400 EL",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="13:00",
            end_time="14:00",
            duration_minutes=60,
            status="REJECTED",
            operator_note="Scheduled charger maintenance on Bay 2",
        ),
        Booking(
            reference_code="BK-1008",
            station_id=stations_by_code["stn-31"].id,
            user_id=driver.id,
            driver_name="Aarav Sharma",
            driver_email="driver@voltslot.in",
            vehicle_model="Tata Punch.ev",
            connector_type="CCS2",
            booking_date=today_str,
            start_time="10:00",
            end_time="11:00",
            duration_minutes=60,
            status="PENDING",
            operator_note="",
        ),
    ]

    db.session.add_all(sample_bookings)
    db.session.commit()
