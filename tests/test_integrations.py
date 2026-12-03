"""Unit tests for WhatsApp/SMS webhooks and moderator auto-update actions."""

import pytest
from backend.database import get_connection, submit_correction, review_correction
from backend.integrations.whatsapp_webhook import verify_whatsapp_webhook, WHATSAPP_VERIFY_TOKEN
from fastapi import HTTPException

def test_whatsapp_webhook_handshake_direct():
    # Valid handshake
    res = verify_whatsapp_webhook(
        hub_mode="subscribe",
        hub_verify_token=WHATSAPP_VERIFY_TOKEN,
        hub_challenge="test_challenge_code"
    )
    assert res.status_code == 200
    assert res.body.decode() == "test_challenge_code"

    # Invalid token raises HTTPException
    with pytest.raises(HTTPException):
        verify_whatsapp_webhook(
            hub_mode="subscribe",
            hub_verify_token="bad_token",
            hub_challenge="test_challenge_code"
        )

def test_moderator_approval_updates_live_route():
    # 1. Submit a correction for Bata -> BUK New Campus
    corr_id = submit_correction({
        "route_type": "city",
        "origin_name": "Sabon Gari Market / Bata",
        "destination_name": "Bayero University Kano (New Campus)",
        "suggested_min_fare": 320,
        "suggested_max_fare": 480,
        "notes": "Verified by NURTW field inspector Aliyu",
        "submitted_by": "Inspector Aliyu"
    })
    
    # 2. Approve correction
    success = review_correction(
        correction_id=corr_id,
        new_status="approved",
        reviewer_notes="Approved by transit coordinator"
    )
    assert success is True

    # 3. Verify route updated in database
    conn = get_connection()
    route = conn.execute("SELECT * FROM city_routes WHERE id = 'cr_bata_to_buk_new'").fetchone()
    conn.close()
    
    assert route["min_fare_ngn"] == 320
    assert route["max_fare_ngn"] == 480
    assert route["verification_status"] == "FIELD_VERIFIED"
    assert route["source"] == "Community Verified Update"

def test_courier_and_registration_endpoints():
    from backend.main import (
        api_register_driver, DriverRegistrationRequest,
        api_register_passenger, PassengerRegistrationRequest,
        api_register_waybill, WaybillRegistrationRequest,
        api_estimate_courier, CourierEstimateRequest,
        api_track_waybill,
        api_update_waybill_status, WaybillStatusUpdateRequest
    )

    # 1. Driver registration
    drv_req = DriverRegistrationRequest(
        full_name="Malam Haruna",
        phone_number="08031112233",
        vehicle_type="Adaidaita Sahu (Keke)",
        plate_number="KMC-999-AB",
        primary_park_or_base="Bata Junction"
    )
    drv_res = api_register_driver(drv_req)
    assert drv_res["success"] is True
    assert drv_res["driver_id"].startswith("DRV-KN-")

    # 2. Passenger registration
    psg_req = PassengerRegistrationRequest(
        full_name="Maryam Lawan",
        phone_number="08149998877",
        emergency_contact_phone="08023334455"
    )
    psg_res = api_register_passenger(psg_req)
    assert psg_res["success"] is True
    assert psg_res["passenger_id"].startswith("PSG-KN-")

    # 3. Courier estimate
    est_req = CourierEstimateRequest(
        service_type="interstate_waybill",
        weight_kg=6.0,
        destination_city="Abuja",
        speed="express"
    )
    est_res = api_estimate_courier(est_req)
    assert est_res["base_fee_ngn"] == 3000
    assert est_res["total_fee_ngn"] > 3000

    # 4. Waybill registration
    wb_req = WaybillRegistrationRequest(
        service_type="interstate_waybill",
        sender_name="Kano Fabric Merchants",
        sender_phone="08035556677",
        pickup_address="Kantin Kwari Market",
        receiver_name="Abuja Boutique",
        receiver_phone="08027778899",
        delivery_address="Wuse Market Plaza",
        destination_city="Abuja",
        weight_kg=12.0
    )
    wb_res = api_register_waybill(wb_req)
    assert wb_res["success"] is True
    tracking_code = wb_res["waybill"]["tracking_code"]
    waybill_id = wb_res["waybill"]["waybill_id"]
    assert tracking_code.startswith("GSL-WB-")

    # 5. Track Waybill
    track_res = api_track_waybill(tracking_code)
    assert track_res["tracking_code"] == tracking_code
    assert len(track_res["tracking_events"]) >= 1

    # 6. Update Waybill Status
    status_req = WaybillStatusUpdateRequest(
        status="in_transit",
        location="Kaduna Toll Gate",
        description="Cargo truck cleared checkpoint en route to Abuja"
    )
    update_res = api_update_waybill_status(waybill_id, status_req)
    assert update_res["success"] is True
    assert update_res["new_status"] == "in_transit"




