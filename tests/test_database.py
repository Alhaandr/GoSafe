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

