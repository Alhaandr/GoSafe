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
