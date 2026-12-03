"""FastAPI backend application for GoSafe&Lux."""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.config import settings
from backend.database import (
    init_db,
    submit_correction,
    get_corrections,
    review_correction,
    get_emergency_contacts,
    get_database_stats,
    get_city_routes,
    get_intercity_routes,
    register_driver,
    get_drivers,
    register_passenger,
    get_passengers,
    estimate_courier_fee,
    register_waybill,
    get_waybills,
    get_waybill_by_tracking,
    update_waybill_status
)
from backend.seed_data import seed_database
from backend.rag_engine import retrieve_transport_context
from backend.prompts import detect_language
from backend.llm_client import llm_client
from backend.speech_service import speech_service
from backend.integrations.whatsapp_webhook import router as webhook_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Grounded AI travel assistant for Kano State, Nigeria powered by open-weight AI."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(webhook_router)

# Startup event to ensure database is created and seeded
@app.on_event("startup")
async def on_startup():
    if not settings.DATABASE_PATH.exists():
        seed_database()

# Request & Response Models
class ChatRequest(BaseModel):
    message: str = Field(..., description="User's query (in Hausa, English, or Pidgin)")
    mode: str = Field(default="city", description="'city' for Kano metropolis, 'travel' for intercity")
    tier: str = Field(default="all", description="'Safe' (budget), 'Lux' (executive), or 'all'")
    language: Optional[str] = Field(default=None, description="Explicit language override: 'hausa', 'english', 'pidgin'")

class ChatResponse(BaseModel):
    reply: str
    mode: str
    detected_language: str
    grounded: bool
    routes_found: int
    routes: List[Dict[str, Any]]
    engine_used: str
    model_used: str

class CorrectionSubmission(BaseModel):
    route_type: str = Field(default="city", description="'city' or 'intercity'")
    route_id: Optional[str] = None
    origin_name: Optional[str] = None
    destination_name: Optional[str] = None
    suggested_min_fare: Optional[int] = None
    suggested_max_fare: Optional[int] = None
    notes: str = Field(..., description="Details on current prices or road conditions")
    submitted_by: Optional[str] = "Anonymous Traveler"

class CorrectionReview(BaseModel):
    status: str = Field(..., description="'approved' or 'rejected'")
    reviewer_notes: Optional[str] = ""

class DriverRegistrationRequest(BaseModel):
    full_name: str = Field(..., description="Full Name of the driver")
    phone_number: str = Field(..., description="Phone number")
    vehicle_type: str = Field(default="Adaidaita Sahu (Keke)", description="Vehicle type")
    plate_number: str = Field(..., description="Vehicle registration plate")
    union_or_badge_no: Optional[str] = Field(default="", description="KAROTA, NURTW or dispatch badge")
    primary_park_or_base: str = Field(..., description="Primary base station or motor park")
    nin_number: Optional[str] = Field(default="", description="National Identity Number")
    emergency_contact: Optional[str] = Field(default="", description="Next of kin / Emergency phone")

class PassengerRegistrationRequest(BaseModel):
    full_name: str = Field(..., description="Full name of commuter")
    phone_number: str = Field(..., description="Phone number")
    email: Optional[str] = Field(default="", description="Email address")
    residential_area: Optional[str] = Field(default="", description="LGA or residential neighborhood")
    frequent_route: Optional[str] = Field(default="", description="Primary commute route")
    emergency_contact_name: Optional[str] = Field(default="", description="Emergency contact name")
    emergency_contact_phone: str = Field(..., description="Emergency contact phone number")

class WaybillRegistrationRequest(BaseModel):
    service_type: str = Field(default="city_courier", description="'city_courier' or 'interstate_waybill'")
    sender_name: str = Field(..., description="Consignor / Sender name")
    sender_phone: str = Field(..., description="Sender phone number")
    pickup_address: str = Field(..., description="Pickup location or departure market/park")
    receiver_name: str = Field(..., description="Consignee / Receiver name")
    receiver_phone: str = Field(..., description="Receiver phone number")
    delivery_address: str = Field(..., description="Delivery address or destination terminal")
    destination_city: str = Field(default="Kano", description="Destination city (e.g., Kano, Abuja, Kaduna, Lagos)")
    package_category: str = Field(default="General Parcel", description="Category of parcel")
    weight_kg: float = Field(default=1.0, ge=0.1, description="Weight in kg")
    declared_value_ngn: int = Field(default=0, ge=0, description="Declared package value in Naira")
    is_fragile: bool = Field(default=False, description="Whether package contains fragile goods")
    speed_tier: str = Field(default="standard", description="'standard' or 'express'")
    assigned_operator_or_driver: Optional[str] = Field(default="Pending Assignment")
    current_hub: Optional[str] = Field(default="")
    notes: Optional[str] = Field(default="")

class CourierEstimateRequest(BaseModel):
    service_type: str = Field(default="city_courier", description="'city_courier' or 'interstate_waybill'")
    weight_kg: float = Field(default=1.0, ge=0.1)
    destination_city: str = Field(default="Kano")
    speed: str = Field(default="standard")
    is_fragile: bool = Field(default=False)
    declared_value: int = Field(default=0, ge=0)

class WaybillStatusUpdateRequest(BaseModel):
    status: str = Field(..., description="New status ('registered', 'received_at_hub', 'in_transit', 'out_for_delivery', 'delivered')")
    location: str = Field(..., description="Current checkpoint or hub location")
    description: str = Field(..., description="Tracking event message")

# API Endpoints
@app.get("/api/health")
async def health_check():
    ollama_ready = llm_client.is_ollama_available()
    stats = get_database_stats()
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "ollama_connected": ollama_ready,
        "default_model": settings.DEFAULT_LLM_MODEL,
        "database_stats": stats
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
        
    detected_lang = payload.language or detect_language(payload.message)
    
    # Run hybrid RAG retrieval
    retrieval = retrieve_transport_context(
        query=payload.message,
        explicit_mode=payload.mode,
        explicit_tier=payload.tier
    )
    
    # Generate grounded response
    llm_res = llm_client.generate_response(
        query=payload.message,
        retrieval_data=retrieval,
        detected_lang=detected_lang
    )
    
    return ChatResponse(
        reply=llm_res["response"],
        mode=retrieval["mode"],
        detected_language=detected_lang,
        grounded=retrieval["found"],
        routes_found=len(retrieval.get("routes", [])),
        routes=retrieval.get("routes", []),
        engine_used=llm_res.get("engine", "local"),
        model_used=llm_res.get("model_used", "unknown")
    )

@app.post("/api/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None)
):
    temp_dir = Path("data/temp_audio")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / file.filename
    
    with open(temp_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
        
    result = await speech_service.transcribe_audio(temp_path, language_hint=language)
    
    # Cleanup temp audio
    try:
        temp_path.unlink()
    except Exception:
        pass
        
    return result

@app.get("/api/routes")
async def list_routes(
    mode: str = Query("city", description="'city' or 'travel'"),
    destination: Optional[str] = None,
    tier: Optional[str] = None
):
    if mode == "travel":
        routes = get_intercity_routes(destination_city=destination, service_tier=tier)
    else:
        routes = get_city_routes()
    return {"mode": mode, "count": len(routes), "routes": routes}

@app.post("/api/corrections")
async def create_correction(data: CorrectionSubmission):
    corr_id = submit_correction(data.model_dump())
    return {
        "success": True,
        "correction_id": corr_id,
        "message": "Thank you! Your correction has been submitted to the moderation queue for field verification."
    }

@app.get("/api/corrections")
async def list_corrections(status: str = Query("pending")):
    corrections = get_corrections(status=status)
    return {"count": len(corrections), "corrections": corrections}

@app.post("/api/corrections/{correction_id}/review")
async def review_user_correction(correction_id: str, review: CorrectionReview):
    if review.status not in ["approved", "rejected"]:
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'.")
    success = review_correction(correction_id, review.status, review.reviewer_notes or "")
    if not success:
        raise HTTPException(status_code=404, detail="Correction ID not found.")
    return {"success": True, "correction_id": correction_id, "new_status": review.status}

@app.get("/api/emergency")
async def emergency_list():
    contacts = get_emergency_contacts()
    return {"count": len(contacts), "contacts": contacts}

# --- Registration Endpoints (Driver, Passenger, Waybill) ---
@app.post("/api/register/driver")
def api_register_driver(payload: DriverRegistrationRequest):
    driver_id = register_driver(payload.model_dump())
    return {
        "success": True,
        "driver_id": driver_id,
        "message": f"Driver {payload.full_name} registered successfully. Badge ID: {driver_id}"
    }

@app.get("/api/register/drivers")
def api_get_drivers(
    query: Optional[str] = Query(None, description="Search by name, plate, base or phone"),
    status: Optional[str] = Query("all", description="Filter by status ('active', 'all')")
):
    drivers = get_drivers(query=query, status=status)
    return {"count": len(drivers), "drivers": drivers}

@app.post("/api/register/passenger")
def api_register_passenger(payload: PassengerRegistrationRequest):
    passenger_id = register_passenger(payload.model_dump())
    return {
        "success": True,
        "passenger_id": passenger_id,
        "message": f"Passenger {payload.full_name} registered successfully. Commuter ID: {passenger_id}"
    }

@app.get("/api/register/passengers")
def api_get_passengers(
    query: Optional[str] = Query(None, description="Search by name, phone or route")
):
    passengers = get_passengers(query=query)
    return {"count": len(passengers), "passengers": passengers}

@app.post("/api/register/waybill")
def api_register_waybill(payload: WaybillRegistrationRequest):
    result = register_waybill(payload.model_dump())
    return {
        "success": True,
        "waybill": result,
        "message": f"Waybill consignment registered successfully! Tracking Code: {result['tracking_code']}"
    }

@app.get("/api/register/waybills")
def api_get_waybills(
    query: Optional[str] = Query(None, description="Search tracking code, sender, receiver, destination"),
    status: Optional[str] = Query("all")
):
    waybills = get_waybills(query=query, status=status)
    return {"count": len(waybills), "waybills": waybills}

# --- Courier Dispatch & Estimation Endpoints ---
@app.post("/api/courier/estimate")
def api_estimate_courier(payload: CourierEstimateRequest):
    estimate = estimate_courier_fee(
        service_type=payload.service_type,
        weight_kg=payload.weight_kg,
        destination_city=payload.destination_city,
        speed=payload.speed,
        is_fragile=payload.is_fragile,
        declared_value=payload.declared_value
    )
    return estimate

@app.get("/api/courier/track/{code}")
def api_track_waybill(code: str):
    wb = get_waybill_by_tracking(code)
    if not wb:
        raise HTTPException(status_code=404, detail="Waybill / Tracking code not found.")
    return wb

@app.post("/api/courier/waybills/{waybill_id}/status")
def api_update_waybill_status(waybill_id: str, payload: WaybillStatusUpdateRequest):
    valid_statuses = ["registered", "received_at_hub", "in_transit", "at_destination_hub", "out_for_delivery", "delivered", "cancelled"]
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    success = update_waybill_status(
        waybill_id=waybill_id,
        status=payload.status,
        location=payload.location,
        description=payload.description
    )
    if not success:
        raise HTTPException(status_code=404, detail="Waybill not found.")
    return {"success": True, "waybill_id": waybill_id, "new_status": payload.status}

# Mount static frontend
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

    @app.get("/")
    async def serve_index():
        return FileResponse(frontend_dir / "index.html")

    @app.get("/admin")
    async def serve_admin():
        return FileResponse(frontend_dir / "admin.html")
