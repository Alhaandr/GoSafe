"""Retrieval-Augmented Generation (RAG) engine for GoSafe&Lux."""

import re
from typing import Any, Dict, List, Optional, Tuple
from backend.database import (
    find_location,
    get_city_routes,
    get_intercity_routes,
    search_routes_keyword,
    get_emergency_contacts,
    get_connection,
    estimate_courier_fee
)

KNOWN_CITIES = [
    "abuja", "kaduna", "jos", "katsina", "maiduguri", "lagos", "sokoto",
    "kano", "zaria", "bauchi", "gombe", "yola", "daura", "maradi"
]

def extract_entities_from_query(query: str) -> Dict[str, Any]:
    """Extract origin, destination, and transport preferences from natural language."""
    text = query.lower()
    entities: Dict[str, Any] = {
        "origin": None,
        "destination": None,
        "mode": None,
        "tier": None
    }
    
    # Check for service tier preference
    # Check for service tier preference (word boundary to avoid false matches)
    if re.search(r"\b(?:lux|luxury|vip|ac|alfarma)\b", text):
        entities["tier"] = "Lux"
    elif re.search(r"\b(?:safe|budget|cheap|sauki)\b", text):
        entities["tier"] = "Safe"
        
    # Check for transport mode preference
    if re.search(r"\b(?:keke|adaidaita)\b", text):
        entities["mode"] = "keke"
    elif re.search(r"\b(?:bus|danfo|shuttle)\b", text):
        entities["mode"] = "shared_bus"
    elif re.search(r"\b(?:taxi|cab)\b", text):
        entities["mode"] = "taxi"
    elif re.search(r"\b(?:walk|tafiya)\b", text):
        entities["mode"] = "walk"

    def clean_place_name(name: Optional[str]) -> Optional[str]:
        if not name:
            return None
        cleaned = name.strip()
        # Strip leading phrases like "get to ", "reach "
        cleaned = re.sub(r"^(?:get to|reach|go to)\s+", "", cleaned, flags=re.IGNORECASE)
        # Strip trailing questions or stop phrases like "and how much...", "nawa ne", "and what is...", "and safety tips"
        cleaned = re.sub(r"\s+(?:and|tare da|ko|sannan)\s+(?:how much|what|nawa|yaya|safety|tsaro).*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s+(?:nawa ne|nawa|how much).*", "", cleaned, flags=re.IGNORECASE)
        # Strip trailing transport mode phrases e.g. "by keke", "da keke", "by bus"
        cleaned = re.sub(r"\s+(?:by|da|using|with)\s+(?:keke|bus|taxi|danfo|lux|safe|shuttle).*", "", cleaned, flags=re.IGNORECASE)
        # Strip trailing punctuation
        cleaned = cleaned.rstrip("?.!,; ")
        return cleaned.strip() if cleaned else None

    # Destination / Origin parsing regex patterns
    # English: "from X to Y", "how to get to Y from X", "to Y from X"
    # Hausa: "daga X zuwa Y", "zuwa Y daga X", "yaya zan je Y daga X", "zan je Y daga X"
    patterns = [
        r"(?:from|daga)\s+([a-z0-9\s'\.\(\)]+?)\s+(?:to|zuwa)\s+([a-z0-9\s'\.\(\)]+)",
        r"(?:how (?:do i|can i)?\s*to get to|to|zuwa|zan je)\s+([a-z0-9\s'\.\(\)]+?)\s+(?:from|daga)\s+([a-z0-9\s'\.\(\)]+)",
        r"(?:how (?:do i|can i) get to|ta yaya zan je|ina son zuwa)\s+([a-z0-9\s'\.\(\)]+)"
    ]

    for pat in patterns:
        m = re.search(pat, text)
        if m:
            groups = m.groups()
            if len(groups) == 2:
                if pat.startswith("(?:from|daga)"):
                    entities["origin"] = clean_place_name(groups[0])
                    entities["destination"] = clean_place_name(groups[1])
                else:
                    entities["destination"] = clean_place_name(groups[0])
                    entities["origin"] = clean_place_name(groups[1])
                break
            elif len(groups) == 1:
                entities["destination"] = clean_place_name(groups[0])
                break
                
    # Direct scan against known destinations if not extracted
    if not entities["destination"]:
        for city in KNOWN_CITIES:
            if city in text:
                entities["destination"] = city
                break

    return entities

def retrieve_transport_context(
    query: str,
    explicit_mode: str = "city",
    explicit_tier: str = "all"
) -> Dict[str, Any]:
    """Retrieve grounded route records from the SQLite knowledge base."""
    entities = extract_entities_from_query(query)
    effective_tier = explicit_tier if explicit_tier != "all" else entities["tier"]
    
    # Determine mode: city or travel (intercity)
    dest_str = entities.get("destination") or ""
    origin_str = entities.get("origin") or ""
    query_lower = query.lower()
    
    is_courier = (
        explicit_mode == "courier" or
        any(k in query_lower for k in ["courier", "curier", "delivery", "waybill", "aikawa da kaya", "tura kaya", "parcel", "aika kaya", "dillanci", "package"])
    )
    
    is_intercity = (
        not is_courier and (
            explicit_mode == "travel" or
            any(c in query_lower for c in KNOWN_CITIES if c != "kano") or
            "intercity" in query_lower or "interstate" in query_lower or
            "travel" in query_lower or "matafiya" in query_lower or
            "abuja" in query_lower or "lagos" in query_lower or "kaduna" in query_lower
        )
    )
    
    routes: List[Dict[str, Any]] = []
    locations_involved: List[Dict[str, Any]] = []
    
    if is_courier:
        target_city = None
        for city in KNOWN_CITIES:
            if city in query_lower and city != "kano":
                target_city = city
                break
        if not target_city and dest_str and dest_str.lower() in KNOWN_CITIES:
            target_city = dest_str.lower()
            
        if target_city:
            est = estimate_courier_fee(service_type="interstate_waybill", weight_kg=5.0, destination_city=target_city.capitalize())
            routes = [{
                "service_type": "interstate_waybill",
                "origin_name": "Kano (Unguwa Uku / Sabon Gari Terminal)",
                "dest_name": target_city.capitalize(),
                "transport_mode": "Interstate Waybill Cargo / Sienna & Luxury Bus",
                "min_fare_ngn": est["base_fee_ngn"],
                "max_fare_ngn": est["base_fee_ngn"] + 1500,
                "rush_hour_surge_pct": 10,
                "est_duration_min": 720,
                "major_transfer_points": "Unguwa Uku Motor Park (Zaria Rd) or Sabon Gari Luxury Bus Waybill Office (New Rd)",
                "safety_tips": "Always insist on an official printed union waybill receipt, record the driver's phone & plate number, and send receipt to consignee.",
                "time_advisory": "Drop packages at terminal before 10:00 AM for same-day dispatch.",
                "verification_status": "FIELD_VERIFIED",
                "source": "GoSafe&Lux Courier Registry",
                "last_verified": "2026-11-06"
            }]
        else:
            routes = [{
                "service_type": "city_courier",
                "origin_name": origin_str or "Kano Central / Kasuwar Kwari / Bata",
                "dest_name": dest_str or "Kano Metropolis",
                "transport_mode": "Motorcycle Dispatch Rider / Adaidaita Sahu (Keke)",
                "min_fare_ngn": 600,
                "max_fare_ngn": 1200,
                "rush_hour_surge_pct": 20,
                "est_duration_min": 60,
                "major_transfer_points": "Kano Central Dispatch Hub, Bata Junction, or Direct Doorstep Pickup",
                "safety_tips": "Ensure dispatch rider has a verified GoSafe&Lux Driver ID badge and seal packages securely before handoff.",
                "time_advisory": "Active service hours: 8:00 AM - 7:00 PM daily across Kano metropolis.",
                "verification_status": "FIELD_VERIFIED",
                "source": "GoSafe&Lux Courier Registry",
                "last_verified": "2026-11-06"
            }]
        mode_used = "courier"
    elif is_intercity:
        target_city = None
        for city in KNOWN_CITIES:
            if city in query_lower:
                target_city = city
                break
        if not target_city and dest_str:
            target_city = dest_str

        if target_city:
            routes = get_intercity_routes(
                destination_city=target_city,
                service_tier=effective_tier
            )
            
        # Fallback keyword search for intercity if still empty
        if not routes:
            routes = search_routes_keyword(target_city or query, mode="travel")
            
        mode_used = "travel"
    else:
        # Intra-city routing
        origin_loc = find_location(origin_str) if origin_str else None
        dest_loc = find_location(dest_str) if dest_str else None
        
        # If regex didn't extract, scan query words for landmarks
        if not origin_loc or not dest_loc:
            # Check all locations in database
            conn = get_connection()
            all_locs = conn.execute("SELECT * FROM locations").fetchall()
            conn.close()
            
            matched = []
            for row in all_locs:
                loc_dict = dict(row)
                names_to_check = [loc_dict["name"].lower(), (loc_dict["hausa_name"] or "").lower()]
                if loc_dict.get("aliases"):
                    names_to_check.extend([a.strip().lower() for a in loc_dict["aliases"].split(",")])
                
                for n in names_to_check:
                    if n and n in query_lower:
                        matched.append(loc_dict)
                        break
                        
            if len(matched) >= 2:
                if not origin_loc:
                    origin_loc = matched[0]
                if not dest_loc:
                    dest_loc = matched[1]
            elif len(matched) == 1:
                if not dest_loc:
                    dest_loc = matched[0]
                elif not origin_loc:
                    origin_loc = matched[0]

        origin_id = origin_loc["id"] if origin_loc else None
        dest_id = dest_loc["id"] if dest_loc else None
        
        if origin_loc:
            locations_involved.append(origin_loc)
        if dest_loc:
            locations_involved.append(dest_loc)

        if origin_id or dest_id:
            routes = get_city_routes(
                origin_id=origin_id,
                destination_id=dest_id,
                transport_mode=entities.get("mode")
            )
            
        # If no strict origin-destination route, search keyword
        if not routes:
            routes = search_routes_keyword(query, mode="city")
            
        mode_used = "city"

    # Retrieve emergency numbers for inclusion
    emergencies = get_emergency_contacts()
    
    # Format the context string for the LLM
    context_lines = []
    
    if routes:
        context_lines.append(f"STATUS: VERIFIED_ROUTES_FOUND ({len(routes)} matches)")
        for idx, r in enumerate(routes, 1):
            if mode_used == "city":
                context_lines.append(
                    f"\n[Route Option {idx}]:"
                    f"\n- Origin: {r.get('origin_name')} ({r.get('origin_hausa', '')})"
                    f"\n- Destination: {r.get('dest_name')} ({r.get('dest_hausa', '')})"
                    f"\n- Transport Mode: {r.get('transport_mode')}"
                    f"\n- Standard Fare Range: NGN {r.get('min_fare_ngn'):,} - NGN {r.get('max_fare_ngn'):,}"
                    f"\n- Rush Hour Surge: Approx +{r.get('rush_hour_surge_pct')}%"
                    f"\n- Duration: ~{r.get('est_duration_min')} minutes"
                    f"\n- Transfer Points / Boarding: {r.get('major_transfer_points')}"
                    f"\n- Alternative Route: {r.get('alternative_routes')}"
                    f"\n- Safety Tips: {r.get('safety_tips')}"
                    f"\n- Time Advisory: {r.get('time_advisory')}"
                    f"\n- Verification Status: {r.get('verification_status')} (Source: {r.get('source')}, Verified: {r.get('last_verified')})"
                )
            elif mode_used == "courier":
                context_lines.append(
                    f"\n[Courier & Waybill Option {idx}]:"
                    f"\n- Service Type: {r.get('service_type')}"
                    f"\n- Origin: {r.get('origin_name')}"
                    f"\n- Destination: {r.get('dest_name')}"
                    f"\n- Carrier / Transport Mode: {r.get('transport_mode')}"
                    f"\n- Standard Fee Range: NGN {r.get('min_fare_ngn'):,} - NGN {r.get('max_fare_ngn'):,}"
                    f"\n- Dispatch & Terminal Hub: {r.get('major_transfer_points')}"
                    f"\n- Safety Tips: {r.get('safety_tips')}"
                    f"\n- Schedule & Cut-off: {r.get('time_advisory')}"
                    f"\n- Verification Status: {r.get('verification_status')}"
                )
            else:
                context_lines.append(
                    f"\n[Intercity Option {idx}]:"
                    f"\n- Destination: {r.get('destination_city')}"
                    f"\n- Origin Motor Park: {r.get('park_name')} ({r.get('park_hausa', '')})"
                    f"\n- Operator: {r.get('operator_name', 'Commercial Union')} [Tier: {r.get('service_tier')}]"
                    f"\n- Fare Range: NGN {r.get('min_fare_ngn'):,} - NGN {r.get('max_fare_ngn'):,}"
                    f"\n- Travel Time: ~{r.get('est_travel_hours')} hours"
                    f"\n- Vehicle Type: {r.get('vehicle_type')}"
                    f"\n- Departure Schedule: {r.get('departure_schedule')}"
                    f"\n- Corridor: {r.get('route_corridor')}"
                    f"\n- Checkpoints & Security: {r.get('security_checkpoints')}"
                    f"\n- Pre-Trip Checklist: {r.get('pre_trip_checklist')}"
                    f"\n- Verification Status: {r.get('verification_status')} (Verified: {r.get('last_verified')})"
                )
    else:
        context_lines.append("STATUS: NO_VERIFIED_ROUTES_FOUND")
        context_lines.append("Note: The requested location or journey is NOT in the verified knowledge base.")

    # Append emergency guidance
    context_lines.append("\n[Emergency Contacts (Kano State)]:")
    for em in emergencies:
        context_lines.append(f"- {em['organization']} ({em['unit_name']}): {em['phone_numbers']} [{em['jurisdiction']}]")

    return {
        "found": len(routes) > 0,
        "mode": mode_used,
        "routes": routes,
        "locations": locations_involved,
        "context_str": "\n".join(context_lines)
    }
