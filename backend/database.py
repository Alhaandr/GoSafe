"""SQLite database management and query interface for GoSafe&Lux."""

import sqlite3
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path

from backend.config import settings

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db() -> None:
    """Initialize database tables according to the approved schema."""
    conn = get_connection()
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS locations (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            hausa_name TEXT,
            category TEXT NOT NULL,           -- market, hub, school, hospital, neighborhood, terminal
            local_government TEXT,            -- Fagge, Dala, Gwale, Nasarawa, Tarauni, etc.
            popular_landmarks TEXT,           -- Comma-separated drop-offs / landmarks
            aliases TEXT,                     -- Comma-separated alternative names & nicknames
            latitude REAL,
            longitude REAL,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS city_routes (
            id TEXT PRIMARY KEY,
            origin_location_id TEXT NOT NULL,
            destination_location_id TEXT NOT NULL,
            transport_mode TEXT NOT NULL,      -- keke (Adaidaita Sahu), shared_bus (Danfo), taxi, walk
            min_fare_ngn INTEGER NOT NULL,
            max_fare_ngn INTEGER NOT NULL,
            rush_hour_surge_pct INTEGER DEFAULT 25,
            est_duration_min INTEGER NOT NULL,
            major_transfer_points TEXT,
            alternative_routes TEXT,
            safety_tips TEXT,
            time_advisory TEXT,
            verification_status TEXT DEFAULT 'PLACEHOLDER', -- PLACEHOLDER or FIELD_VERIFIED
            source TEXT DEFAULT 'Field Survey Placeholder',
            last_verified TEXT NOT NULL,
            FOREIGN KEY (origin_location_id) REFERENCES locations(id),
            FOREIGN KEY (destination_location_id) REFERENCES locations(id)
        );

        CREATE TABLE IF NOT EXISTS motor_parks (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            hausa_name TEXT,
            location_id TEXT,
            primary_destinations TEXT NOT NULL,
            operating_hours TEXT NOT NULL,
            facilities TEXT,
            safety_rating TEXT,
            verification_status TEXT DEFAULT 'PLACEHOLDER',
            source TEXT DEFAULT 'Field Survey Placeholder',
            last_verified TEXT NOT NULL,
            FOREIGN KEY (location_id) REFERENCES locations(id)
        );

        CREATE TABLE IF NOT EXISTS operators (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            tier TEXT NOT NULL,                -- Safe (Budget/Mass), Lux (Executive/AC)
            park_id TEXT,
            contact_phone TEXT,
            booking_type TEXT,                 -- park_counter, online_or_terminal, phone
            fleet_types TEXT,
            FOREIGN KEY (park_id) REFERENCES motor_parks(id)
        );

        CREATE TABLE IF NOT EXISTS intercity_routes (
            id TEXT PRIMARY KEY,
            origin_park_id TEXT NOT NULL,
            destination_city TEXT NOT NULL,
            operator_id TEXT,
            service_tier TEXT NOT NULL,        -- Safe, Lux
            min_fare_ngn INTEGER NOT NULL,
            max_fare_ngn INTEGER NOT NULL,
            est_travel_hours REAL NOT NULL,
            departure_schedule TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            route_corridor TEXT,
            security_checkpoints TEXT,
            pre_trip_checklist TEXT,
            verification_status TEXT DEFAULT 'PLACEHOLDER',
            source TEXT DEFAULT 'Field Survey Placeholder',
            last_verified TEXT NOT NULL,
            FOREIGN KEY (origin_park_id) REFERENCES motor_parks(id),
            FOREIGN KEY (operator_id) REFERENCES operators(id)
        );

        CREATE TABLE IF NOT EXISTS community_corrections (
            id TEXT PRIMARY KEY,
            route_type TEXT NOT NULL,          -- city or intercity
            route_id TEXT,
            origin_name TEXT,
            destination_name TEXT,
            suggested_min_fare INTEGER,
            suggested_max_fare INTEGER,
            notes TEXT NOT NULL,
            submitted_by TEXT DEFAULT 'Anonymous Traveler',
            status TEXT DEFAULT 'pending',     -- pending, approved, rejected
            submitted_at TEXT NOT NULL,
            reviewer_notes TEXT
        );

        CREATE TABLE IF NOT EXISTS emergency_contacts (
            id TEXT PRIMARY KEY,
            organization TEXT NOT NULL,
            unit_name TEXT NOT NULL,
            phone_numbers TEXT NOT NULL,
            jurisdiction TEXT NOT NULL,
            coverage_area TEXT NOT NULL,
            verification_status TEXT DEFAULT 'PLACEHOLDER'
        );

        CREATE TABLE IF NOT EXISTS registered_drivers (
            id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            plate_number TEXT NOT NULL,
            union_or_badge_no TEXT,
            primary_park_or_base TEXT NOT NULL,
            nin_number TEXT,
            emergency_contact TEXT,
            status TEXT DEFAULT 'active',
            registered_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS registered_passengers (
            id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            email TEXT,
            residential_area TEXT,
            frequent_route TEXT,
            emergency_contact_name TEXT,
            emergency_contact_phone TEXT NOT NULL,
            registered_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS registered_waybills (
            id TEXT PRIMARY KEY,
            tracking_code TEXT UNIQUE NOT NULL,
            service_type TEXT NOT NULL,           -- city_courier, interstate_waybill
            sender_name TEXT NOT NULL,
            sender_phone TEXT NOT NULL,
            pickup_address TEXT NOT NULL,
            receiver_name TEXT NOT NULL,
            receiver_phone TEXT NOT NULL,
            delivery_address TEXT NOT NULL,
            destination_city TEXT NOT NULL,
            package_category TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            declared_value_ngn INTEGER NOT NULL,
            is_fragile INTEGER DEFAULT 0,
            speed_tier TEXT DEFAULT 'standard',   -- standard, express
            delivery_fee_ngn INTEGER NOT NULL,
            assigned_operator_or_driver TEXT,
            current_hub TEXT,
            status TEXT DEFAULT 'registered',     -- registered, received_at_hub, in_transit, out_for_delivery, delivered
            notes TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS waybill_tracking_events (
            id TEXT PRIMARY KEY,
            waybill_id TEXT NOT NULL,
            status TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (waybill_id) REFERENCES registered_waybills(id)
        );

        -- Performance Indexes for search
        CREATE INDEX IF NOT EXISTS idx_city_routes_nodes ON city_routes(origin_location_id, destination_location_id);
        CREATE INDEX IF NOT EXISTS idx_intercity_dest ON intercity_routes(destination_city);
        CREATE INDEX IF NOT EXISTS idx_locations_name ON locations(name);
        CREATE INDEX IF NOT EXISTS idx_corrections_status ON community_corrections(status);
        CREATE INDEX IF NOT EXISTS idx_waybill_tracking ON registered_waybills(tracking_code);
        CREATE INDEX IF NOT EXISTS idx_drivers_phone ON registered_drivers(phone_number);
        CREATE INDEX IF NOT EXISTS idx_passengers_phone ON registered_passengers(phone_number);
        """)
    conn.close()

def find_location(query: str) -> Optional[Dict[str, Any]]:
    """Match a location by ID, English name, Hausa name, or alias."""
    if not query:
        return None
    cleaned = query.strip().lower()
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Exact ID
    cursor.execute("SELECT * FROM locations WHERE lower(id) = ?", (cleaned,))
    row = cursor.fetchone()
    if row:
        conn.close()
        return dict(row)
        
    # 2. Exact match on name or hausa_name
    cursor.execute("""
        SELECT * FROM locations 
        WHERE lower(name) = ? OR lower(hausa_name) = ?
    """, (cleaned, cleaned))
    row = cursor.fetchone()
    if row:
        conn.close()
        return dict(row)

    # 3. Substring match on aliases, landmarks, name
    cursor.execute("""
        SELECT * FROM locations 
        WHERE lower(name) LIKE ? 
           OR lower(hausa_name) LIKE ? 
           OR lower(aliases) LIKE ? 
           OR lower(popular_landmarks) LIKE ?
        LIMIT 1
    """, (f"%{cleaned}%", f"%{cleaned}%", f"%{cleaned}%", f"%{cleaned}%"))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_city_routes(
    origin_id: Optional[str] = None,
    destination_id: Optional[str] = None,
    transport_mode: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieve city routes matching origin, destination, and/or transport mode."""
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT cr.*, 
               o.name as origin_name, o.hausa_name as origin_hausa, o.local_government as origin_lga,
               d.name as dest_name, d.hausa_name as dest_hausa, d.local_government as dest_lga
        FROM city_routes cr
        JOIN locations o ON cr.origin_location_id = o.id
        JOIN locations d ON cr.destination_location_id = d.id
        WHERE 1=1
    """
    params = []
    if origin_id and destination_id:
        query += " AND ((cr.origin_location_id = ? AND cr.destination_location_id = ?) OR (cr.origin_location_id = ? AND cr.destination_location_id = ?))"
        params.extend([origin_id, destination_id, destination_id, origin_id])
    elif origin_id:
        query += " AND (cr.origin_location_id = ? OR cr.destination_location_id = ?)"
        params.extend([origin_id, origin_id])
    elif destination_id:
        query += " AND (cr.destination_location_id = ? OR cr.origin_location_id = ?)"
        params.extend([destination_id, destination_id])
    if transport_mode and transport_mode.lower() != "all":
        query += " AND lower(cr.transport_mode) = ?"
        params.append(transport_mode.lower())
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_intercity_routes(
    destination_city: Optional[str] = None,
    service_tier: Optional[str] = None,
    origin_park_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieve intercity routes matching destination, tier, or departure park."""
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT ir.*, 
               p.name as park_name, p.hausa_name as park_hausa, p.operating_hours, p.safety_rating,
               op.name as operator_name, op.contact_phone as operator_phone, op.booking_type
        FROM intercity_routes ir
        JOIN motor_parks p ON ir.origin_park_id = p.id
        LEFT JOIN operators op ON ir.operator_id = op.id
        WHERE 1=1
    """
    params = []
    if destination_city:
        query += " AND lower(ir.destination_city) LIKE ?"
        params.append(f"%{destination_city.strip().lower()}%")
    if service_tier and service_tier.lower() != "all":
        query += " AND lower(ir.service_tier) = ?"
        params.append(service_tier.strip().lower())
    if origin_park_id:
        query += " AND ir.origin_park_id = ?"
        params.append(origin_park_id)
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def search_routes_keyword(keyword: str, mode: str = "city") -> List[Dict[str, Any]]:
    """Fuzzy fallback search on all fields for loose queries."""
    clean_kw = keyword.strip().lower()
    if mode == "city":
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT cr.*, 
                   o.name as origin_name, o.hausa_name as origin_hausa,
                   d.name as dest_name, d.hausa_name as dest_hausa
            FROM city_routes cr
            JOIN locations o ON cr.origin_location_id = o.id
            JOIN locations d ON cr.destination_location_id = d.id
            WHERE lower(o.name) LIKE ? OR lower(o.hausa_name) LIKE ? OR lower(o.aliases) LIKE ?
               OR lower(d.name) LIKE ? OR lower(d.hausa_name) LIKE ? OR lower(d.aliases) LIKE ?
               OR lower(cr.major_transfer_points) LIKE ?
            LIMIT 6
        """, (f"%{clean_kw}%", f"%{clean_kw}%", f"%{clean_kw}%",
              f"%{clean_kw}%", f"%{clean_kw}%", f"%{clean_kw}%", f"%{clean_kw}%"))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ir.*, 
                   p.name as park_name, p.hausa_name as park_hausa,
                   op.name as operator_name
            FROM intercity_routes ir
            JOIN motor_parks p ON ir.origin_park_id = p.id
            LEFT JOIN operators op ON ir.operator_id = op.id
            WHERE lower(ir.destination_city) LIKE ? 
               OR lower(p.name) LIKE ? 
               OR lower(p.primary_destinations) LIKE ?
            LIMIT 6
        """, (f"%{clean_kw}%", f"%{clean_kw}%", f"%{clean_kw}%"))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

def submit_correction(data: Dict[str, Any]) -> str:
    """Submit a community fare/route update into the moderation queue."""
    correction_id = f"corr_{uuid.uuid4().hex[:10]}"
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        conn.execute("""
            INSERT INTO community_corrections (
                id, route_type, route_id, origin_name, destination_name,
                suggested_min_fare, suggested_max_fare, notes, submitted_by,
                status, submitted_at, reviewer_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, '')
        """, (
            correction_id,
            data.get("route_type", "city"),
            data.get("route_id"),
            data.get("origin_name"),
            data.get("destination_name"),
            data.get("suggested_min_fare"),
            data.get("suggested_max_fare"),
            data.get("notes", ""),
            data.get("submitted_by", "Anonymous Traveler"),
            now_str
        ))
    conn.close()
    return correction_id

def get_corrections(status: Optional[str] = "pending") -> List[Dict[str, Any]]:
    """Fetch user corrections (e.g., for moderation review)."""
    conn = get_connection()
    cursor = conn.cursor()
    if status and status != "all":
        cursor.execute("SELECT * FROM community_corrections WHERE status = ? ORDER BY submitted_at DESC", (status,))
    else:
        cursor.execute("SELECT * FROM community_corrections ORDER BY submitted_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def review_correction(correction_id: str, new_status: str, reviewer_notes: str = "") -> bool:
    """Moderator action on a user fare/route update.
    
    If approved, applies the updated fare range to the underlying route in the database.
    """
    now_date = datetime.utcnow().strftime("%Y-%m-%d")
    conn = get_connection()
    with conn:
        # Fetch correction details first
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM community_corrections WHERE id = ?", (correction_id,))
        corr = cursor.fetchone()
        if not corr:
            conn.close()
            return False
            
        corr_dict = dict(corr)
        
        # Update correction moderation status
        conn.execute("""
            UPDATE community_corrections 
            SET status = ?, reviewer_notes = ? 
            WHERE id = ?
        """, (new_status, reviewer_notes, correction_id))
        
        # If approved, update live route fares in database
        if new_status == "approved":
            min_fare = corr_dict.get("suggested_min_fare")
            max_fare = corr_dict.get("suggested_max_fare")
            route_id = corr_dict.get("route_id")
            origin_name = (corr_dict.get("origin_name") or "").strip().lower()
            dest_name = (corr_dict.get("destination_name") or "").strip().lower()
            
            if min_fare and max_fare:
                if route_id:
                    # Update by explicit route_id
                    conn.execute("""
                        UPDATE city_routes 
                        SET min_fare_ngn = ?, max_fare_ngn = ?, last_verified = ?, source = 'Community Verified Update', verification_status = 'FIELD_VERIFIED'
                        WHERE id = ?
                    """, (min_fare, max_fare, now_date, route_id))
                    conn.execute("""
                        UPDATE intercity_routes 
                        SET min_fare_ngn = ?, max_fare_ngn = ?, last_verified = ?, source = 'Community Verified Update', verification_status = 'FIELD_VERIFIED'
                        WHERE id = ?
                    """, (min_fare, max_fare, now_date, route_id))
                elif origin_name and dest_name:
                    # Resolve locations and update matching city routes
                    cursor.execute("""
                        SELECT cr.id FROM city_routes cr
                        JOIN locations o ON cr.origin_location_id = o.id
                        JOIN locations d ON cr.destination_location_id = d.id
                        WHERE (lower(o.name) LIKE ? OR lower(o.aliases) LIKE ?)
                          AND (lower(d.name) LIKE ? OR lower(d.aliases) LIKE ?)
                    """, (f"%{origin_name}%", f"%{origin_name}%", f"%{dest_name}%", f"%{dest_name}%"))
                    matching_routes = cursor.fetchall()
                    for mr in matching_routes:
                        conn.execute("""
                            UPDATE city_routes 
                            SET min_fare_ngn = ?, max_fare_ngn = ?, last_verified = ?, source = 'Community Verified Update', verification_status = 'FIELD_VERIFIED'
                            WHERE id = ?
                        """, (min_fare, max_fare, now_date, mr[0]))
    conn.close()
    return True

def get_emergency_contacts() -> List[Dict[str, Any]]:
    """Retrieve verified Kano emergency and road safety phone numbers."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM emergency_contacts")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_database_stats() -> Dict[str, int]:
    """Retrieve count of entities in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    stats = {}
    for table in [
        "locations", "city_routes", "motor_parks", "operators", "intercity_routes", 
        "community_corrections", "emergency_contacts", 
        "registered_drivers", "registered_passengers", "registered_waybills"
    ]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = cursor.fetchone()[0]
    conn.close()
    return stats

# --- Driver Registration & Management ---
def register_driver(data: Dict[str, Any]) -> str:
    """Register a new commercial or courier driver in Kano."""
    driver_id = f"DRV-KN-{uuid.uuid4().hex[:6].upper()}"
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        conn.execute("""
            INSERT INTO registered_drivers (
                id, full_name, phone_number, vehicle_type, plate_number,
                union_or_badge_no, primary_park_or_base, nin_number,
                emergency_contact, status, registered_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            driver_id,
            data.get("full_name", "").strip(),
            data.get("phone_number", "").strip(),
            data.get("vehicle_type", "Adaidaita Sahu (Keke)"),
            data.get("plate_number", "").strip().upper(),
            data.get("union_or_badge_no", "").strip(),
            data.get("primary_park_or_base", "").strip(),
            data.get("nin_number", "").strip(),
            data.get("emergency_contact", "").strip(),
            data.get("status", "active"),
            now_str
        ))
    conn.close()
    return driver_id

def get_drivers(query: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve registered drivers with optional search."""
    conn = get_connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM registered_drivers WHERE 1=1"
    params = []
    if status and status != "all":
        sql += " AND status = ?"
        params.append(status)
    if query:
        q = f"%{query.strip().lower()}%"
        sql += " AND (lower(full_name) LIKE ? OR lower(phone_number) LIKE ? OR lower(plate_number) LIKE ? OR lower(primary_park_or_base) LIKE ?)"
        params.extend([q, q, q, q])
    sql += " ORDER BY registered_at DESC"
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- Passenger Registration & Management ---
def register_passenger(data: Dict[str, Any]) -> str:
    """Register a frequent commuter or traveler for safety & dispatch records."""
    passenger_id = f"PSG-KN-{uuid.uuid4().hex[:6].upper()}"
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        conn.execute("""
            INSERT INTO registered_passengers (
                id, full_name, phone_number, email, residential_area,
                frequent_route, emergency_contact_name, emergency_contact_phone,
                registered_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            passenger_id,
            data.get("full_name", "").strip(),
            data.get("phone_number", "").strip(),
            data.get("email", "").strip(),
            data.get("residential_area", "").strip(),
            data.get("frequent_route", "").strip(),
            data.get("emergency_contact_name", "").strip(),
            data.get("emergency_contact_phone", "").strip(),
            now_str
        ))
    conn.close()
    return passenger_id

def get_passengers(query: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve registered passengers."""
    conn = get_connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM registered_passengers WHERE 1=1"
    params = []
    if query:
        q = f"%{query.strip().lower()}%"
        sql += " AND (lower(full_name) LIKE ? OR lower(phone_number) LIKE ? OR lower(residential_area) LIKE ? OR lower(frequent_route) LIKE ?)"
        params.extend([q, q, q, q])
    sql += " ORDER BY registered_at DESC"
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- Courier & Waybill Delivery Engine ---
INTERSTATE_BASE_RATES = {
    "abuja": 3000,
    "kaduna": 2000,
    "jos": 2500,
    "katsina": 1800,
    "sokoto": 3200,
    "maiduguri": 3800,
    "lagos": 5500,
    "zaria": 1600,
    "bauchi": 2400,
    "gombe": 2800,
    "yola": 4000,
    "port harcourt": 6500,
    "ibadan": 5000,
}

def estimate_courier_fee(
    service_type: str = "city_courier",
    weight_kg: float = 1.0,
    destination_city: str = "Kano",
    speed: str = "standard",
    is_fragile: bool = False,
    declared_value: int = 0
) -> Dict[str, Any]:
    """Calculate grounded courier dispatch and interstate waybill delivery rates."""
    weight = max(0.5, float(weight_kg))
    dest_clean = (destination_city or "Kano").strip().lower()
    
    if service_type == "city_courier" or dest_clean == "kano":
        base_fee = 600
        # ₦150 per extra kg above 2kg
        weight_fee = int(max(0, weight - 2.0) * 150)
        speed_surcharge = 400 if speed.lower() == "express" else 0
        fragile_fee = 250 if is_fragile else 0
        insurance_fee = int(declared_value * 0.01) if declared_value > 20000 else 0
        total_fee = base_fee + weight_fee + speed_surcharge + fragile_fee + insurance_fee
        eta = "2 - 4 hours (Same Day)" if speed.lower() == "express" else "Within 24 hours"
        vehicle_recommendation = "Motorcycle Dispatch Rider or Adaidaita Sahu (Keke)"
    else:
        # Interstate Waybill Cargo
        base_fee = INTERSTATE_BASE_RATES.get(dest_clean, 3000)
        # ₦200 per extra kg above 5kg
        weight_fee = int(max(0, weight - 5.0) * 200)
        speed_surcharge = 1500 if speed.lower() == "express" else 0
        fragile_fee = 500 if is_fragile else 0
        insurance_fee = int(declared_value * 0.01) if declared_value > 50000 else 0
        total_fee = base_fee + weight_fee + speed_surcharge + fragile_fee + insurance_fee
        eta = "Next Day Morning" if speed.lower() == "express" else "24 - 48 hours"
        vehicle_recommendation = "Interstate Sienna / Commercial Luxury Bus Terminal Office"

    return {
        "service_type": service_type,
        "destination_city": destination_city,
        "weight_kg": weight,
        "speed": speed,
        "base_fee_ngn": base_fee,
        "weight_fee_ngn": weight_fee,
        "speed_surcharge_ngn": speed_surcharge,
        "fragile_fee_ngn": fragile_fee,
        "insurance_fee_ngn": insurance_fee,
        "total_fee_ngn": total_fee,
        "estimated_arrival": eta,
        "recommended_carrier": vehicle_recommendation
    }

def register_waybill(data: Dict[str, Any]) -> Dict[str, Any]:
    """Register and dispatch a waybill consignment with tracking generation."""
    waybill_id = f"WB-{uuid.uuid4().hex[:8].upper()}"
    tracking_code = f"GSL-WB-{uuid.uuid4().hex[:6].upper()}"
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    
    service_type = data.get("service_type", "city_courier")
    weight_kg = float(data.get("weight_kg", 1.0))
    destination_city = data.get("destination_city", "Kano")
    speed_tier = data.get("speed_tier", "standard")
    is_fragile = 1 if data.get("is_fragile") else 0
    declared_val = int(data.get("declared_value_ngn", 0) or 0)
    
    # Calculate fee if not provided
    fee_estimate = estimate_courier_fee(
        service_type=service_type,
        weight_kg=weight_kg,
        destination_city=destination_city,
        speed=speed_tier,
        is_fragile=bool(is_fragile),
        declared_value=declared_val
    )
    delivery_fee = int(data.get("delivery_fee_ngn") or fee_estimate["total_fee_ngn"])
    
    current_hub = data.get("current_hub") or ("Kano Central Dispatch Hub" if service_type == "city_courier" else "Sabon Gari / Unguwa Uku Terminal")
    status = data.get("status", "registered")

    conn = get_connection()
    with conn:
        conn.execute("""
            INSERT INTO registered_waybills (
                id, tracking_code, service_type, sender_name, sender_phone,
                pickup_address, receiver_name, receiver_phone, delivery_address,
                destination_city, package_category, weight_kg, declared_value_ngn,
                is_fragile, speed_tier, delivery_fee_ngn, assigned_operator_or_driver,
                current_hub, status, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            waybill_id,
            tracking_code,
            service_type,
            data.get("sender_name", "").strip(),
            data.get("sender_phone", "").strip(),
            data.get("pickup_address", "").strip(),
            data.get("receiver_name", "").strip(),
            data.get("receiver_phone", "").strip(),
            data.get("delivery_address", "").strip(),
            destination_city.strip(),
            data.get("package_category", "General Parcel"),
            weight_kg,
            declared_val,
            is_fragile,
            speed_tier,
            delivery_fee,
            data.get("assigned_operator_or_driver", "Pending Assignment"),
            current_hub,
            status,
            data.get("notes", ""),
            now_str
        ))
        
        # Add initial tracking event
        event_id = f"EVT-{uuid.uuid4().hex[:8]}"
        conn.execute("""
            INSERT INTO waybill_tracking_events (
                id, waybill_id, status, location, description, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            event_id,
            waybill_id,
            status,
            current_hub,
            f"Waybill consignment registered and logged at {current_hub}.",
            now_str
        ))
    conn.close()

    return {
        "waybill_id": waybill_id,
        "tracking_code": tracking_code,
        "delivery_fee_ngn": delivery_fee,
        "status": status,
        "current_hub": current_hub,
        "created_at": now_str
    }

def get_waybills(query: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve all waybills with optional search query."""
    conn = get_connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM registered_waybills WHERE 1=1"
    params = []
    if status and status != "all":
        sql += " AND status = ?"
        params.append(status)
    if query:
        q = f"%{query.strip().lower()}%"
        sql += """ AND (
            lower(tracking_code) LIKE ? OR lower(sender_name) LIKE ? OR 
            lower(receiver_name) LIKE ? OR lower(destination_city) LIKE ? OR
            lower(pickup_address) LIKE ? OR lower(delivery_address) LIKE ?
        )"""
        params.extend([q, q, q, q, q, q])
    sql += " ORDER BY created_at DESC"
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_waybill_by_tracking(tracking_code_or_id: str) -> Optional[Dict[str, Any]]:
    """Fetch complete waybill details and tracking event history."""
    if not tracking_code_or_id:
        return None
    code_clean = tracking_code_or_id.strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM registered_waybills 
        WHERE lower(tracking_code) = ? OR lower(id) = ?
    """, (code_clean.lower(), code_clean.lower()))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
    
    wb_dict = dict(row)
    # Fetch events
    cursor.execute("""
        SELECT * FROM waybill_tracking_events 
        WHERE waybill_id = ? 
        ORDER BY timestamp ASC
    """, (wb_dict["id"],))
    events = cursor.fetchall()
    conn.close()
    wb_dict["tracking_events"] = [dict(e) for e in events]
    return wb_dict

def update_waybill_status(waybill_id: str, status: str, location: str, description: str) -> bool:
    """Update shipment status and append tracking timeline event."""
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM registered_waybills WHERE id = ? OR tracking_code = ?", (waybill_id, waybill_id))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False
        real_id = row[0]
        
        conn.execute("""
            UPDATE registered_waybills 
            SET status = ?, current_hub = ?
            WHERE id = ?
        """, (status, location, real_id))
        
        event_id = f"EVT-{uuid.uuid4().hex[:8]}"
        conn.execute("""
            INSERT INTO waybill_tracking_events (
                id, waybill_id, status, location, description, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (event_id, real_id, status, location, description, now_str))
    conn.close()
    return True

