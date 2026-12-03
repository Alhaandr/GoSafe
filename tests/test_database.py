"""Unit tests for SQLite database operations and schemas in GoSafe&Lux."""

import pytest
from backend.database import (
    init_db,
    find_location,
    get_city_routes,
    get_intercity_routes,
    submit_correction,
    get_corrections,
    review_correction,
    get_emergency_contacts,
    get_database_stats
)
from backend.seed_data import seed_database

@pytest.fixture(autouse=True)
def setup_db():
    seed_database()

def test_locations_seeded():
    stats = get_database_stats()
    assert stats["locations"] >= 15
    assert stats["city_routes"] >= 15
    assert stats["motor_parks"] >= 5
    assert stats["intercity_routes"] >= 10

def test_find_location_by_alias():
    # Bata is an alias for Sabon Gari
    loc = find_location("Bata")
    assert loc is not None
    assert "Sabon Gari" in loc["name"]

    # Kwari alias
    loc_kwari = find_location("Kwari")
    assert loc_kwari is not None
    assert "Kantin Kwari" in loc_kwari["name"]

    # Zoo alias
    loc_zoo = find_location("Gidan Zoo")
    assert loc_zoo is not None
    assert "Zoo" in loc_zoo["name"]

def test_city_route_retrieval():
    routes = get_city_routes(origin_id="loc_sabon_gari", destination_id="loc_buk_new")
    assert len(routes) >= 1
    r = routes[0]
    assert r["min_fare_ngn"] > 0
    assert r["max_fare_ngn"] >= r["min_fare_ngn"]
    assert r["verification_status"] == "PLACEHOLDER"
    assert "2026" in r["last_verified"]

def test_intercity_route_safe_and_lux():
    routes = get_intercity_routes(destination_city="Abuja")
    assert len(routes) >= 2
    tiers = {r["service_tier"] for r in routes}
    assert "Safe" in tiers
    assert "Lux" in tiers

def test_community_corrections_flow():
    corr_id = submit_correction({
        "route_type": "city",
        "origin_name": "Bata",
        "destination_name": "BUK New Campus",
        "suggested_min_fare": 300,
        "suggested_max_fare": 450,
        "notes": "Fuel price rose to ₦1150/L at Bata filling station",
        "submitted_by": "Driver Aliyu"
    })
    assert corr_id.startswith("corr_")

    pending = get_corrections(status="pending")
    matched = [c for c in pending if c["id"] == corr_id]
    assert len(matched) == 1
    assert matched[0]["suggested_min_fare"] == 300

    # Moderator review
    updated = review_correction(corr_id, "approved", "Verified with park marshal")
    assert updated is True

    pending_after = get_corrections(status="pending")
    assert not any(c["id"] == corr_id for c in pending_after)

def test_emergency_contacts():
    contacts = get_emergency_contacts()
    assert len(contacts) >= 4
    orgs = [c["organization"] for c in contacts]
    assert any("Police" in org for org in orgs)
    assert any("FRSC" in org for org in orgs)
    assert any("KAROTA" in org for org in orgs)

def test_driver_registration():
    from backend.database import register_driver, get_drivers
    drv_id = register_driver({
        "full_name": "Hamisu Dan Keke",
        "phone_number": "08039988112",
        "vehicle_type": "Adaidaita Sahu (Keke)",
        "plate_number": "KMC-777-ZZ",
        "union_or_badge_no": "KAROTA/2026/888",
        "primary_park_or_base": "Kasuwar Kwari",
        "nin_number": "NIN-12345678901",
        "emergency_contact": "08021112233"
    })
    assert drv_id.startswith("DRV-KN-")
    drivers = get_drivers(query="Hamisu")
    assert any(d["id"] == drv_id for d in drivers)
    assert any(d["plate_number"] == "KMC-777-ZZ" for d in drivers)

def test_passenger_registration():
    from backend.database import register_passenger, get_passengers
    psg_id = register_passenger({
        "full_name": "Zainab Aliyu",
        "phone_number": "08140001122",
        "email": "zainab@example.com",
        "residential_area": "Nasarawa GRA",
        "frequent_route": "Nasarawa to State Secretariat",
        "emergency_contact_name": "Malam Aliyu",
        "emergency_contact_phone": "08033334455"
    })
    assert psg_id.startswith("PSG-KN-")
    passengers = get_passengers(query="Zainab")
    assert any(p["id"] == psg_id for p in passengers)
    assert any(p["emergency_contact_phone"] == "08033334455" for p in passengers)

def test_waybill_registration_and_tracking():
    from backend.database import register_waybill, get_waybill_by_tracking, update_waybill_status, get_waybills
    wb_data = register_waybill({
        "service_type": "city_courier",
        "sender_name": "Mallam Danladi",
        "sender_phone": "08051112233",
        "pickup_address": "Shop 12, Kantin Kwari",
        "receiver_name": "Balarabe Shop",
        "receiver_phone": "08072223344",
        "delivery_address": "BUK Old Campus Gate",
        "destination_city": "Kano",
        "package_category": "Textiles & Clothes",
        "weight_kg": 3.5,
        "declared_value_ngn": 50000,
        "is_fragile": False,
        "speed_tier": "express",
        "notes": "Urgent delivery before 2 PM"
    })
    assert wb_data["tracking_code"].startswith("GSL-WB-")
    assert wb_data["delivery_fee_ngn"] > 600

    # Track waybill
    wb = get_waybill_by_tracking(wb_data["tracking_code"])
    assert wb is not None
    assert wb["sender_name"] == "Mallam Danladi"
    assert len(wb["tracking_events"]) >= 1

    # Update status
    updated = update_waybill_status(wb["id"], "in_transit", "Bata Dispatch Hub", "Dispatched to rider")
    assert updated is True
    wb_updated = get_waybill_by_tracking(wb_data["tracking_code"])
    assert wb_updated["status"] == "in_transit"
    assert len(wb_updated["tracking_events"]) >= 2

def test_courier_fee_estimation():
    from backend.database import estimate_courier_fee
    # City estimate
    city_est = estimate_courier_fee(service_type="city_courier", weight_kg=1.0, destination_city="Kano")
    assert city_est["base_fee_ngn"] == 600
    assert city_est["total_fee_ngn"] >= 600

    # Interstate estimate to Abuja
    inter_est = estimate_courier_fee(service_type="interstate_waybill", weight_kg=10.0, destination_city="Abuja")
    assert inter_est["base_fee_ngn"] == 3000
    assert inter_est["total_fee_ngn"] > 3000


