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

        -- Performance Indexes for search
        CREATE INDEX IF NOT EXISTS idx_city_routes_nodes ON city_routes(origin_location_id, destination_location_id);
        CREATE INDEX IF NOT EXISTS idx_intercity_dest ON intercity_routes(destination_city);
        CREATE INDEX IF NOT EXISTS idx_locations_name ON locations(name);
        CREATE INDEX IF NOT EXISTS idx_corrections_status ON community_corrections(status);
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
    for table in ["locations", "city_routes", "motor_parks", "operators", "intercity_routes", "community_corrections", "emergency_contacts"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = cursor.fetchone()[0]
    conn.close()
    return stats
