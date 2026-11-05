"""WhatsApp Cloud API and SMS Gateway Webhook Integration for GoSafe&Lux.

Enables commuters in Kano without smart apps or with feature phones
to interact with GoSafe&Lux via WhatsApp or standard SMS.
"""

import os
from typing import Any, Dict, Optional
from fastapi import APIRouter, Request, Response, HTTPException, Query
from fastapi.responses import PlainTextResponse

from backend.rag_engine import retrieve_transport_context
from backend.prompts import detect_language
from backend.llm_client import llm_client

router = APIRouter(prefix="/api/webhook", tags=["webhooks"])

WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "gosafe_kano_verify_token_2026")

@router.get("/whatsapp")
def verify_whatsapp_webhook(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_verify_token: Optional[str] = Query(None, alias="hub.verify_token"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge")
):
    """Meta WhatsApp Cloud API webhook handshake."""
    if hub_mode == "subscribe" and hub_verify_token == WHATSAPP_VERIFY_TOKEN:
        return PlainTextResponse(content=hub_challenge or "", status_code=200)
    raise HTTPException(status_code=403, detail="Verification token mismatch.")

@router.post("/whatsapp")
async def handle_whatsapp_message(request: Request):
    """Processes inbound WhatsApp messages and formats answers for WhatsApp chat."""
    payload = await request.json()
    
    try:
        entry = payload.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        
        if not messages:
            return {"status": "no_messages"}
            
        msg = messages[0]
        sender_phone = msg.get("from")
        text_body = msg.get("text", {}).get("body", "").strip()
        
        if not text_body:
            return {"status": "empty_body"}

        # Determine mode
        mode = "travel" if any(c in text_body.lower() for c in ["abuja", "lagos", "kaduna", "jos", "katsina", "travel"]) else "city"
        detected_lang = detect_language(text_body)

        # Run RAG
        retrieval = retrieve_transport_context(query=text_body, explicit_mode=mode)
        llm_res = llm_client.generate_response(
            query=text_body,
            retrieval_data=retrieval,
            detected_lang=detected_lang
        )

        reply_text = llm_res["response"]
        
        # In production with WHATSAPP_ACCESS_TOKEN, send message back via Meta Cloud API:
        # POST https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages
        
        return {
            "status": "processed",
            "sender": sender_phone,
            "detected_lang": detected_lang,
            "reply": reply_text
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.post("/sms")
async def handle_sms_webhook(request: Request):
    """Processes inbound SMS from Twilio or GSM gateways (TwiML response)."""
    form_data = await request.form()
    sender = form_data.get("From", "Unknown")
    body = form_data.get("Body", "").strip()

    if not body:
        twiml = "<Response><Message>GoSafe&Lux: Please send your origin and destination in Kano.</Message></Response>"
        return Response(content=twiml, media_type="application/xml")

    mode = "travel" if any(c in body.lower() for c in ["abuja", "lagos", "kaduna", "jos", "katsina"]) else "city"
    detected_lang = detect_language(body)

    retrieval = retrieve_transport_context(query=body, explicit_mode=mode)
    llm_res = llm_client.generate_response(
        query=body,
        retrieval_data=retrieval,
        detected_lang=detected_lang
    )

    # For SMS, keep it concise (under 320 chars if possible)
    reply_sms = llm_res["response"]
    if len(reply_sms) > 400:
        lines = reply_sms.split("\n")
        reply_sms = "\n".join(lines[:6]) + "\n(Safe travels with GoSafe&Lux)"

    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{reply_sms}</Message>
</Response>"""
    return Response(content=twiml, media_type="application/xml")
