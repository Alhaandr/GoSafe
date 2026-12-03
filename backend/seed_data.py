"""Seed dataset for GoSafe&Lux.

Contains 45+ realistic Kano transport entities across:
- Locations & Major Terminals (Kano metropolis)
- Intra-City Routes (Adaidaita Sahu / Keke, Danfo buses, town taxis)
- Motor Parks (Interstate hubs: Unguwa Uku, Naibawa, Sabon Gari Luxury, etc.)
- Transport Operators (NURTW, Kano Line, GIGM, GUO, etc.)
- Intercity Routes (Mode B: Safe vs Lux tiers)
- Verified Emergency Services (KAROTA, FRSC, Police)

NOTE: In accordance with safety guardrails, all records are explicitly flagged
as PLACEHOLDER data pending field research validation.
"""

from typing import Any, Dict, List
from backend.database import get_connection, init_db

LOCATIONS: List[Dict[str, Any]] = [
    {
        "id": "loc_sabon_gari",
        "name": "Sabon Gari Market / Bata",
        "hausa_name": "Kasuwar Sabon Gari / Bata",
        "category": "market",
        "local_government": "Fagge",
        "popular_landmarks": "Bata Junction, France Road, Abubakar Rimi Market Gate, Church Road",
        "aliases": "Bata, Kasuwar Rimi, Sabon Gari, France Road, Yan Kura",
        "latitude": 12.0022,
        "longitude": 8.5350,
        "description": "Busiest commercial hub and central transit junction connecting old and new city areas."
    },
    {
        "id": "loc_kantin_kwari",
        "name": "Kantin Kwari Textile Market",
        "hausa_name": "Kasuwar Kwari",
        "category": "market",
        "local_government": "Fagge",
        "popular_landmarks": "Ibrahim Taiwo Road, Unity Road, Kwari Mosque",
        "aliases": "Kwari, Kantin Kwari, Taiwo Road, Unity Road",
        "latitude": 11.9950,
        "longitude": 8.5250,
        "description": "West Africa's largest textile market with intense morning and afternoon congestion."
    },
    {
        "id": "loc_kurmi",
        "name": "Kurmi Market",
        "hausa_name": "Kasuwar Kurmi",
        "category": "market",
        "local_government": "Kano Municipal",
        "popular_landmarks": "Emir's Palace (Fada), Kofar Kudu, Central Mosque (Masallacin Juma'a)",
        "aliases": "Kurmi, Kasuwar Kurmi, Fada, Kofar Kudu, Old City",
        "latitude": 11.9890,
        "longitude": 8.5130,
        "description": "Historic traditional craft, spices, and herbal market inside the ancient walled city."
    },
    {
        "id": "loc_dawanau",
        "name": "Dawanau International Grains Market",
        "hausa_name": "Kasuwar Hatsi ta Dawanau",
        "category": "market",
        "local_government": "Dawakin Tofa",
        "popular_landmarks": "Katsina Road Junction, Grain Silos, Dawanau Motor Park",
        "aliases": "Dawanau, Kasuwar Dawanau, Yan Hatsi",
        "latitude": 12.0833,
        "longitude": 8.4550,
        "description": "Massive international grains distribution center on the northern outskirts."
    },
    {
        "id": "loc_kofar_ruwa",
        "name": "Kofar Ruwa Market",
        "hausa_name": "Kasuwar Kofar Ruwa",
        "category": "market",
        "local_government": "Dala",
        "popular_landmarks": "Kofar Ruwa Gate, Building Materials Section, Katsina Road Flyover",
        "aliases": "Kofar Ruwa, Yan Karfe, Kofar Ruwa Gate",
        "latitude": 12.0160,
        "longitude": 8.5080,
        "description": "Prominent hub for ironworks, hardware, tools and northern transit links."
    },
    {
        "id": "loc_buk_new",
        "name": "Bayero University Kano (New Campus)",
        "hausa_name": "Jami'ar Bayero (Sabuwar Haraba)",
        "category": "school",
        "local_government": "Gwale",
        "popular_landmarks": "Gwarzo Road Main Gate, Convocation Arena, BUK Staff Quarters",
        "aliases": "BUK New Campus, BUK Permanent Site, Gwarzo Road BUK, Sabuwar BUK",
        "latitude": 11.9780,
        "longitude": 8.4320,
        "description": "Main academic campus on Gwarzo road with thousands of daily student commuters."
    },
    {
        "id": "loc_buk_old",
        "name": "Bayero University Kano (Old Campus)",
        "hausa_name": "Jami'ar Bayero (Tsohuwar Haraba)",
        "category": "school",
        "local_government": "Kano Municipal",
        "popular_landmarks": "Kabuga Gate, College of Health Sciences, Danbatta House",
        "aliases": "BUK Old Site, BUK Old Campus, Kabuga BUK, Tsohuwar BUK",
        "latitude": 11.9920,
        "longitude": 8.4850,
        "description": "Original university campus near Kabuga gate, dense student residences."
    },
    {
        "id": "loc_makia",
        "name": "Mallam Aminu Kano International Airport (MAKIA)",
        "hausa_name": "Filin Jirgin Sama na Kano",
        "category": "terminal",
        "local_government": "Fagge",
        "popular_landmarks": "Domestic Terminal, International Wing, Airport Road Roundabout",
        "aliases": "MAKIA, Airport, Filin Jirgi, Kano Airport, Kano Airport (MAKIA)",
        "latitude": 12.0475,
        "longitude": 8.5247,
        "description": "International aviation hub with designated airport taxis and keke drop-off points."
    },
    {
        "id": "loc_akth",
        "name": "Aminu Kano Teaching Hospital (AKTH)",
        "hausa_name": "Asibitin Koyarwa na Aminu Kano",
        "category": "hospital",
        "local_government": "Tarauni",
        "popular_landmarks": "Zaria Road Gate, Emergency Ward (Accident & Emergency), Doctors Quarters",
        "aliases": "AKTH, Teaching Hospital, Asibitin Aminu Kano, Aminu Kano Teaching Hospital (AKTH), Aminu Kano Teaching Hospital",
        "latitude": 11.9560,
        "longitude": 8.5430,
        "description": "Premier referral hospital situated along the main southern corridor (Zaria Road)."
    },
    {
        "id": "loc_murtala_hospital",
        "name": "Murtala Muhammad Specialist Hospital",
        "hausa_name": "Babban Asibitin Murtala",
        "category": "hospital",
        "local_government": "Kano Municipal",
        "popular_landmarks": "Kofar Mata, Gidan Dan Hausa, Yan Kayan Lambu",
        "aliases": "Murtala Hospital, Asibitin Murtala, Kofar Mata",
        "latitude": 11.9960,
        "longitude": 8.5170,
        "description": "Major public hospital in the heart of the city near Kofar Mata."
    },
    {
        "id": "loc_nasarawa_gra",
        "name": "Nasarawa GRA / Government House",
        "hausa_name": "Nasarawa GRA / Gidan Gwamnati",
        "category": "neighborhood",
        "local_government": "Nasarawa",
        "popular_landmarks": "State Road, Government House Roundabout, Race Course, Central Post Office",
        "aliases": "GRA, Nasarawa, Government House, State Road, Race Course",
        "latitude": 11.9910,
        "longitude": 8.5420,
        "description": "Administrative district, upscale residential and government office zone."
    },
    {
        "id": "loc_gidan_zoo",
        "name": "Kano Zoological Garden (Gidan Zoo)",
        "hausa_name": "Gidan Zoo",
        "category": "hub",
        "local_government": "Tarauni",
        "popular_landmarks": "Zoo Road, Trade Fair Complex, Ado Bayero Mall (Shoprite)",
        "aliases": "Zoo, Gidan Zoo, Zoo Road, Shoprite, Trade Fair",
        "latitude": 11.9680,
        "longitude": 8.5290,
        "description": "High-traffic leisure and commercial district along Zoo Road."
    },
    {
        "id": "loc_dala",
        "name": "Dala Hill & Cultural Quarter",
        "hausa_name": "Dutsen Dala",
        "category": "neighborhood",
        "local_government": "Dala",
        "popular_landmarks": "Dutsen Dala Stairway, Dala Orthopedic Hospital, Yalwa",
        "aliases": "Dala, Dutsen Dala, Dala Hill, Orthopedic",
        "latitude": 12.0080,
        "longitude": 8.5110,
        "description": "Historic settlement center and site of National Orthopaedic Hospital Dala."
    },
    {
        "id": "loc_tarauni",
        "name": "Tarauni Market & Junction",
        "hausa_name": "Kasuwar Tarauni",
        "category": "neighborhood",
        "local_government": "Tarauni",
        "popular_landmarks": "Tarauni Junction, Maiduguri Road Underpass, Yan Lemo",
        "aliases": "Tarauni, Yan Lemo, Maiduguri Road",
        "latitude": 11.9700,
        "longitude": 8.5520,
        "description": "Connecting hub between central Kano and southeastern road networks."
    },
    {
        "id": "loc_unguwa_uku",
        "name": "Unguwa Uku Motor Park & Flyover",
        "hausa_name": "Tashar Unguwa Uku",
        "category": "terminal",
        "local_government": "Tarauni",
        "popular_landmarks": "Zaria Road Flyover, Yan Kaba Bypass, NURTW Main Terminal",
        "aliases": "Unguwa Uku, Tashar Zaria, Tashar Abuja, Yan Kaba",
        "latitude": 11.9420,
        "longitude": 8.5680,
        "description": "The definitive southern transit gateway for all traffic to Abuja, Kaduna, Jos, and Bauchi."
    },
    {
        "id": "loc_naibawa",
        "name": "Naibawa Flyover & Motor Park",
        "hausa_name": "Tashar Naibawa",
        "category": "terminal",
        "local_government": "Kumbotso",
        "popular_landmarks": "Naibawa Bridge, Zaria Road Bypass, Western Bypass junction",
        "aliases": "Naibawa, Tashar Naibawa, Naibawa Flyover",
        "latitude": 11.9310,
        "longitude": 8.5580,
        "description": "Strategic intersection and motor park on the southern boundary."
    }
]

CITY_ROUTES: List[Dict[str, Any]] = [
    {
        "id": "cr_bata_to_buk_new",
        "origin_location_id": "loc_sabon_gari",
        "destination_location_id": "loc_buk_new",
        "transport_mode": "keke",
        "min_fare_ngn": 250,
        "max_fare_ngn": 400,
        "rush_hour_surge_pct": 30,
        "est_duration_min": 35,
        "major_transfer_points": "Direct keke or switch at Kabuga / BUK Old Campus",
        "alternative_routes": "Via Ibrahim Taiwo Road -> Kabuga -> Gwarzo Road",
        "safety_tips": "Ensure the Adaidaita Sahu has visible Kano State registration markings. Late evenings, confirm driver destination before boarding.",
        "time_advisory": "Heavy gridlock during 7:30-9:00 AM student rush and 4:30-6:30 PM closing hours.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_bata_to_buk_new_bus",
        "origin_location_id": "loc_sabon_gari",
        "destination_location_id": "loc_buk_new",
        "transport_mode": "shared_bus",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 45,
        "major_transfer_points": "Board Danfo at Bata under bridge; terminates at BUK New Campus gate",
        "alternative_routes": "Via Silver Jubilee roundabout and Gwarzo Expressway",
        "safety_tips": "Keep phones and wallets secure in front pockets while boarding in crowded queue.",
        "time_advisory": "Buses fill quickly between 7:00 AM and 8:30 AM.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_bata_to_kwari",
        "origin_location_id": "loc_sabon_gari",
        "destination_location_id": "loc_kantin_kwari",
        "transport_mode": "keke",
        "min_fare_ngn": 100,
        "max_fare_ngn": 200,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 12,
        "major_transfer_points": "Direct trip along Ibrahim Taiwo Road",
        "alternative_routes": "Short distance; walkable in 20 mins via France Road / Unity Road",
        "safety_tips": "Kwari entry points are heavily crowded; hold on to bags tightly.",
        "time_advisory": "Market closes around 6:00 PM; post-market traffic on Taiwo road is intense.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_bata_to_kurmi",
        "origin_location_id": "loc_sabon_gari",
        "destination_location_id": "loc_kurmi",
        "transport_mode": "keke",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 25,
        "est_duration_min": 18,
        "major_transfer_points": "Drop at Kofar Mata or Emir's Palace gate and walk inside",
        "alternative_routes": "Via Post Office -> State Road -> Kofar Nassarawa",
        "safety_tips": "Streets inside Kurmi are narrow; kekes cannot enter the inner alleyways.",
        "time_advisory": "Best visited mid-morning (10:00 AM - 1:00 PM) before peak heat.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_kwari_to_dawanau",
        "origin_location_id": "loc_kantin_kwari",
        "destination_location_id": "loc_dawanau",
        "transport_mode": "shared_bus",
        "min_fare_ngn": 200,
        "max_fare_ngn": 350,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 40,
        "major_transfer_points": "Board along Katsina Road or Kofar Ruwa flyover",
        "alternative_routes": "Via Kofar Ruwa -> Katsina Expressway",
        "safety_tips": "Do not carry large sums of uncounted cash openly when arriving at Dawanau.",
        "time_advisory": "Thursday and Sunday are peak trading days; expect higher transit volume.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_makia_to_nasarawa_gra",
        "origin_location_id": "loc_makia",
        "destination_location_id": "loc_nasarawa_gra",
        "transport_mode": "taxi",
        "min_fare_ngn": 1500,
        "max_fare_ngn": 3000,
        "rush_hour_surge_pct": 15,
        "est_duration_min": 20,
        "major_transfer_points": "Direct airport taxi from terminal ranks",
        "alternative_routes": "Via Airport Road -> Race Course -> Government House",
        "safety_tips": "Use registered airport car-hire association counters inside arrivals hall.",
        "time_advisory": "Flights arriving after 8:00 PM will face higher taxi bargaining rates.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_makia_to_bata_keke",
        "origin_location_id": "loc_makia",
        "destination_location_id": "loc_sabon_gari",
        "transport_mode": "keke",
        "min_fare_ngn": 200,
        "max_fare_ngn": 350,
        "rush_hour_surge_pct": 25,
        "est_duration_min": 15,
        "major_transfer_points": "Walk outside airport security perimeter to Airport Road for regular keke",
        "alternative_routes": "Via Hadejia Road roundabout",
        "safety_tips": "Airport security does not permit standard kekes directly onto tarmac ramps.",
        "time_advisory": "Consistent flow throughout daylight hours.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_kofar_ruwa_to_buk_old",
        "origin_location_id": "loc_kofar_ruwa",
        "destination_location_id": "loc_buk_old",
        "transport_mode": "keke",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 18,
        "major_transfer_points": "Via Kabuga junction",
        "alternative_routes": "Through Dala quarter",
        "safety_tips": "Moderate speed along Kabuga corridor; check change before disembarking.",
        "time_advisory": "Smooth outside of Jumu'ah Friday prayer hours (12:30 - 2:30 PM).",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_tarauni_to_akth",
        "origin_location_id": "loc_tarauni",
        "destination_location_id": "loc_akth",
        "transport_mode": "keke",
        "min_fare_ngn": 100,
        "max_fare_ngn": 200,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 10,
        "major_transfer_points": "Straight shot along Zaria Road",
        "alternative_routes": "Direct route, very accessible",
        "safety_tips": "Emergency hospital patient drop-off allowed directly at casualty gate.",
        "time_advisory": "Available 24 hours due to hospital emergencies, but night fares double.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_gidan_zoo_to_bata",
        "origin_location_id": "loc_gidan_zoo",
        "destination_location_id": "loc_sabon_gari",
        "transport_mode": "keke",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 25,
        "est_duration_min": 20,
        "major_transfer_points": "Zoo Road -> Silver Jubilee Roundabout -> Bata",
        "alternative_routes": "Via Trade Fair -> State Road",
        "safety_tips": "Beware of sudden stops along busy commercial stretches on Zoo Road.",
        "time_advisory": "Weekends around Ado Bayero Mall see heavy afternoon visitor volume.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_dala_to_sabon_gari",
        "origin_location_id": "loc_dala",
        "destination_location_id": "loc_sabon_gari",
        "transport_mode": "keke",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 15,
        "major_transfer_points": "Via Kofar Mazugal or Katsina Road",
        "alternative_routes": "Through Fagge residential district",
        "safety_tips": "Negotiate fare before boarding if traveling with heavy luggage.",
        "time_advisory": "Even flow throughout the day.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_unguwa_uku_to_bata",
        "origin_location_id": "loc_unguwa_uku",
        "destination_location_id": "loc_sabon_gari",
        "transport_mode": "keke",
        "min_fare_ngn": 200,
        "max_fare_ngn": 350,
        "rush_hour_surge_pct": 30,
        "est_duration_min": 25,
        "major_transfer_points": "Direct along Zaria Road / Maiduguri Road flyover",
        "alternative_routes": "Danfo bus available for ₦150 from park gate",
        "safety_tips": "Do not accept unsolicited luggage carriage assistance from touts at park entry.",
        "time_advisory": "High morning traffic entering city; high evening rush exiting.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_naibawa_to_kwari",
        "origin_location_id": "loc_naibawa",
        "destination_location_id": "loc_kantin_kwari",
        "transport_mode": "shared_bus",
        "min_fare_ngn": 150,
        "max_fare_ngn": 250,
        "rush_hour_surge_pct": 20,
        "est_duration_min": 30,
        "major_transfer_points": "Danfo from Naibawa directly to Ibrahim Taiwo Road",
        "alternative_routes": "Keke available for ₦300-₦450",
        "safety_tips": "Alight carefully at Taiwo road stops; watch out for motorcycle couriers.",
        "time_advisory": "Best to depart before 8:00 AM for early morning market traders.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_buk_old_to_buk_new",
        "origin_location_id": "loc_buk_old",
        "destination_location_id": "loc_buk_new",
        "transport_mode": "shared_bus",
        "min_fare_ngn": 100,
        "max_fare_ngn": 150,
        "rush_hour_surge_pct": 10,
        "est_duration_min": 15,
        "major_transfer_points": "BUK official inter-campus shuttle or student keke",
        "alternative_routes": "Keke costs ₦150 - ₦250",
        "safety_tips": "Show university student ID card when boarding designated student shuttles.",
        "time_advisory": "Runs constantly during semester lecture hours (7:30 AM - 6:00 PM).",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "cr_murtala_to_nasarawa",
        "origin_location_id": "loc_murtala_hospital",
        "destination_location_id": "loc_nasarawa_gra",
        "transport_mode": "keke",
        "min_fare_ngn": 100,
        "max_fare_ngn": 180,
        "rush_hour_surge_pct": 15,
        "est_duration_min": 10,
        "major_transfer_points": "Via State Road",
        "alternative_routes": "Walkable in 15 mins for healthy adults",
        "safety_tips": "Well-lit and generally secure route.",
        "time_advisory": "Minimal traffic bottlenecks.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    }
]

MOTOR_PARKS: List[Dict[str, Any]] = [
    {
        "id": "park_unguwa_uku",
        "name": "Unguwa Uku Motor Park (Zaria Road)",
        "hausa_name": "Tashar Unguwa Uku",
        "location_id": "loc_unguwa_uku",
        "primary_destinations": "Abuja, Kaduna, Zaria, Jos, Bauchi, Gombe, Yola",
        "operating_hours": "05:00 - 18:30 (Union marshals and checkpoint security active)",
        "facilities": "Mosque, passenger waiting shed, loading platforms, canteen, NURTW booking desk",
        "safety_rating": "High (Regulated union park with manifest documentation)",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "park_naibawa",
        "name": "Naibawa Motor Park",
        "hausa_name": "Tashar Naibawa",
        "location_id": "loc_naibawa",
        "primary_destinations": "Katsina, Daura, Maradi (Niger Republic), Funtua",
        "operating_hours": "06:00 - 18:00",
        "facilities": "Union offices, loading lanes, convenience stalls",
        "safety_rating": "Medium-High (NURTW/RTEAN managed)",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "park_sabon_gari_luxury",
        "name": "Sabon Gari Luxury Bus Terminal (New Road)",
        "hausa_name": "Tashar Motocin Alfarma ta Sabon Gari",
        "location_id": "loc_sabon_gari",
        "primary_destinations": "Lagos, Ibadan, Onitsha, Port Harcourt, Enugu, Benin City, Calabar, Asaba",
        "operating_hours": "05:30 - 21:00 (Private operator gates with nighttime security)",
        "facilities": "Private operator lounges, ticketing offices, parcel cargo services, restrooms",
        "safety_rating": "Very High (Private company terminals, baggage screening, manifest ID verification)",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "park_kofar_ruwa",
        "name": "Kofar Ruwa Motor Park",
        "hausa_name": "Tashar Kofar Ruwa",
        "location_id": "loc_kofar_ruwa",
        "primary_destinations": "Katsina, Sokoto, Gusau (Zamfara), Birnin Kebbi",
        "operating_hours": "06:00 - 17:30",
        "facilities": "Loading bays, mechanical repair services",
        "safety_rating": "Medium (Union marshaled; always confirm route security status for Zamfara axis)",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "park_dawanau",
        "name": "Dawanau Motor Park",
        "hausa_name": "Tashar Dawanau",
        "location_id": "loc_dawanau",
        "primary_destinations": "Kazaure, Daura, Niger Republic border, Bichi, Danbatta",
        "operating_hours": "06:00 - 18:00",
        "facilities": "Grain freight loading, rural transit depot",
        "safety_rating": "Medium (Heavy commercial trucks; verify vehicle roadworthiness)",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    }
]

OPERATORS: List[Dict[str, Any]] = [
    {
        "id": "op_nurtw_unguwa_uku",
        "name": "NURTW Unguwa Uku Line (Safe Budget)",
        "tier": "Safe",
        "park_id": "park_unguwa_uku",
        "contact_phone": "+234-803-000-0001 (Placeholder)",
        "booking_type": "park_counter",
        "fleet_types": "Toyota Sienna 7-seater, Toyota HiAce 14-seater buses"
    },
    {
        "id": "op_kano_line",
        "name": "Kano Line (State Mass Transit)",
        "tier": "Safe",
        "park_id": "park_unguwa_uku",
        "contact_phone": "+234-802-000-0002 (Placeholder)",
        "booking_type": "park_counter",
        "fleet_types": "Coaster buses, 18-seater standard buses"
    },
    {
        "id": "op_gigm",
        "name": "God is Good Motors (GIGM Kano Terminal - Lux)",
        "tier": "Lux",
        "park_id": "park_sabon_gari_luxury",
        "contact_phone": "+234-813-985-1120 (Placeholder)",
        "booking_type": "online_or_terminal",
        "fleet_types": "Executive Mercedes Sprinter & Jet Mover (Air-conditioned, USB ports, speed-governed)"
    },
    {
        "id": "op_guo",
        "name": "GUO Transport Co. (Lux)",
        "tier": "Lux",
        "park_id": "park_sabon_gari_luxury",
        "contact_phone": "+234-700-012-3456 (Placeholder)",
        "booking_type": "online_or_terminal",
        "fleet_types": "Luxury Marco Polo VIP Sleeper Coaches & Executive HiAce"
    },
    {
        "id": "op_young_shall_grow",
        "name": "Young Shall Grow Motors (Lux)",
        "tier": "Lux",
        "park_id": "park_sabon_gari_luxury",
        "contact_phone": "+234-803-300-4455 (Placeholder)",
        "booking_type": "online_or_terminal",
        "fleet_types": "Double-axle air-conditioned luxury cruisers"
    },
    {
        "id": "op_rtean_naibawa",
        "name": "RTEAN Naibawa Express (Safe)",
        "tier": "Safe",
        "park_id": "park_naibawa",
        "contact_phone": "+234-806-000-0003 (Placeholder)",
        "booking_type": "park_counter",
        "fleet_types": "Shared Peugeot Station Wagons & HiAce buses"
    }
]

INTERCITY_ROUTES: List[Dict[str, Any]] = [
    {
        "id": "ir_kano_abuja_safe",
        "origin_park_id": "park_unguwa_uku",
        "destination_city": "Abuja",
        "operator_id": "op_nurtw_unguwa_uku",
        "service_tier": "Safe",
        "min_fare_ngn": 7000,
        "max_fare_ngn": 9500,
        "est_travel_hours": 6.5,
        "departure_schedule": "First car leaves 06:00 AM; departures every 30-45 mins as vehicles fill until 2:00 PM.",
        "vehicle_type": "Toyota Sienna (7-seater) or Toyota HiAce (14-seater)",
        "route_corridor": "Kano -> Zaria -> Kaduna Eastern Bypass -> Abuja (Zuba / Utako)",
        "security_checkpoints": "Military and police checkpoints active along Zaria expressway and Kaduna-Abuja tollway.",
        "pre_trip_checklist": "1. Arrive at Unguwa Uku before 8:00 AM for daylight travel. 2. Write full name and next-of-kin in official NURTW paper manifest. 3. Avoid night travel. 4. Keep national NIN or ID card accessible.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_abuja_lux",
        "origin_park_id": "park_sabon_gari_luxury",
        "destination_city": "Abuja",
        "operator_id": "op_gigm",
        "service_tier": "Lux",
        "min_fare_ngn": 14000,
        "max_fare_ngn": 22000,
        "est_travel_hours": 5.5,
        "departure_schedule": "Scheduled prompt departures at 06:45 AM and 07:30 AM (Online seat booking).",
        "vehicle_type": "Mercedes Sprinter / Jet Mover (Full AC, reclining leather seats, GPS tracking, USB chargers)",
        "route_corridor": "Kano -> Zaria bypass -> Kaduna -> Abuja (Utako Terminal)",
        "security_checkpoints": "Company speed-monitored vehicles with verified fleet telematics.",
        "pre_trip_checklist": "1. Reserve seat online 24 hours in advance to secure front or window seats. 2. Arrive 30 mins before dispatch for automated luggage tagging. 3. Free SMS tracking link sent to family.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_kaduna_safe",
        "origin_park_id": "park_unguwa_uku",
        "destination_city": "Kaduna",
        "operator_id": "op_nurtw_unguwa_uku",
        "service_tier": "Safe",
        "min_fare_ngn": 3500,
        "max_fare_ngn": 5000,
        "est_travel_hours": 2.7,
        "departure_schedule": "Continuous loading from 06:00 AM until 4:30 PM.",
        "vehicle_type": "Toyota Sharon / Sienna (7-seater) or Golf / Vectra car",
        "route_corridor": "Kano -> Kwanar Dawaki -> Zaria -> Maraban Jos -> Kaduna Kawo Park",
        "security_checkpoints": "Regular FRSC and police patrols on Kano-Zaria dual carriage highway.",
        "pre_trip_checklist": "1. Verify driver has spare tire and wheel wrench before departure. 2. Ensure driver adheres to speed limits.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_kaduna_lux",
        "origin_park_id": "park_sabon_gari_luxury",
        "destination_city": "Kaduna",
        "operator_id": "op_gigm",
        "service_tier": "Lux",
        "min_fare_ngn": 7500,
        "max_fare_ngn": 11000,
        "est_travel_hours": 2.2,
        "departure_schedule": "Scheduled departure 07:15 AM and 12:00 PM.",
        "vehicle_type": "Executive AC Mini-coach with Wi-Fi and chilled refreshments",
        "route_corridor": "Kano -> Kaduna Central terminal",
        "security_checkpoints": "Monitored company route with direct communication.",
        "pre_trip_checklist": "1. Book via terminal kiosk or app. 2. Air-conditioned comfort; light jacket recommended.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_jos_safe",
        "origin_park_id": "park_unguwa_uku",
        "destination_city": "Jos",
        "operator_id": "op_nurtw_unguwa_uku",
        "service_tier": "Safe",
        "min_fare_ngn": 4500,
        "max_fare_ngn": 6500,
        "est_travel_hours": 4.5,
        "departure_schedule": "Morning departures between 06:30 AM and 11:00 AM.",
        "vehicle_type": "Station wagon / Toyota Sienna / HiAce bus",
        "route_corridor": "Kano -> Wudil -> Birnin Kudu -> Toro -> Jos Bauchi Road",
        "security_checkpoints": "Checkpoints at border boundaries between Kano, Jigawa, and Plateau states.",
        "pre_trip_checklist": "1. Jos weather is noticeably colder; carry warm clothing. 2. Depart early to arrive in Jos well before dusk.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_katsina_safe",
        "origin_park_id": "park_naibawa",
        "destination_city": "Katsina",
        "operator_id": "op_rtean_naibawa",
        "service_tier": "Safe",
        "min_fare_ngn": 2500,
        "max_fare_ngn": 3800,
        "est_travel_hours": 2.2,
        "departure_schedule": "Leaves continuously every 20-30 minutes from 06:30 AM to 5:00 PM.",
        "vehicle_type": "Toyota Carina / Golf car or 14-seater bus",
        "route_corridor": "Kano -> Bichi -> Kazaure / Charanchi -> Katsina Kofar Kwaya",
        "security_checkpoints": "Military and police safety checkpoints along the Bichi-Charanchi road.",
        "pre_trip_checklist": "1. Carry valid identification. 2. Naibawa or Kofar Ruwa both offer reliable departures.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_lagos_safe",
        "origin_park_id": "park_sabon_gari_luxury",
        "destination_city": "Lagos",
        "operator_id": "op_kano_line",
        "service_tier": "Safe",
        "min_fare_ngn": 16000,
        "max_fare_ngn": 22000,
        "est_travel_hours": 19.0,
        "departure_schedule": "Single morning convoy departure at 06:30 AM.",
        "vehicle_type": "50-seater standard commercial coach or 18-seater bus",
        "route_corridor": "Kano -> Kaduna -> Bida / Mokwa -> Jebba -> Ilorin -> Ibadan -> Lagos (Ojota / Maza Maza)",
        "security_checkpoints": "Multiple state borders and interstate transit patrols.",
        "pre_trip_checklist": "1. Long journey: carry water, non-perishable snacks, and power bank. 2. Verify luggage tags match ticket counter receipt.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_lagos_lux",
        "origin_park_id": "park_sabon_gari_luxury",
        "destination_city": "Lagos",
        "operator_id": "op_guo",
        "service_tier": "Lux",
        "min_fare_ngn": 26000,
        "max_fare_ngn": 38000,
        "est_travel_hours": 17.5,
        "departure_schedule": "Morning VIP departure at 06:15 AM sharp (Gate closes 05:45 AM).",
        "vehicle_type": "Luxury AC sleeper/recliner coach with steward, in-bus entertainment, and monitored rest stops",
        "route_corridor": "Kano -> Kaduna Bypass -> Ilorin Expressway -> Lagos (Jibowu / Cele Terminal)",
        "security_checkpoints": "Tracked convoy with verified security stops at designated partner facilities.",
        "pre_trip_checklist": "1. Book 48 hours prior for prime lower-deck reclining seats. 2. Luggage allowance is 20kg per ticket. 3. Free device charging on board.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_maiduguri_safe",
        "origin_park_id": "park_unguwa_uku",
        "destination_city": "Maiduguri",
        "operator_id": "op_nurtw_unguwa_uku",
        "service_tier": "Safe",
        "min_fare_ngn": 6500,
        "max_fare_ngn": 9000,
        "est_travel_hours": 7.0,
        "departure_schedule": "Strict morning departures only (06:00 AM - 08:30 AM). No late afternoon departures permitted.",
        "vehicle_type": "Toyota HiAce bus or 7-seater Sienna",
        "route_corridor": "Kano -> Dutse -> Azare -> Potiskum -> Damaturu -> Maiduguri",
        "security_checkpoints": "Military clearance gates at Damaturu entrance and Maiduguri checkpoint.",
        "pre_trip_checklist": "1. MUST leave early in the morning; road curfew applies after 5:00 PM along certain northeastern corridors. 2. Carry physical National Identity Card (NIN) at all times.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    },
    {
        "id": "ir_kano_sokoto_safe",
        "origin_park_id": "park_kofar_ruwa",
        "destination_city": "Sokoto",
        "operator_id": "op_kano_line",
        "service_tier": "Safe",
        "min_fare_ngn": 5500,
        "max_fare_ngn": 7500,
        "est_travel_hours": 6.5,
        "departure_schedule": "Departs 06:30 AM - 09:00 AM from Kofar Ruwa.",
        "vehicle_type": "14-seater bus / Station Wagon",
        "route_corridor": "Kano -> Katsina -> Funtua -> Talata Mafara -> Sokoto (or Northern route via Jibia)",
        "security_checkpoints": "Joint security task force checkpoints.",
        "pre_trip_checklist": "1. Confirm current route status with the Kofar Ruwa park chairman before boarding. 2. Do not travel at night.",
        "verification_status": "PLACEHOLDER",
        "source": "Field Survey Placeholder",
        "last_verified": "2026-11-01"
    }
]

EMERGENCY_CONTACTS: List[Dict[str, Any]] = [
    {
        "id": "em_police_kano",
        "organization": "Nigeria Police Force (Kano State Command)",
        "unit_name": "State Emergency Control Room",
        "phone_numbers": "08032419754, 08123821575 (Placeholder - To verify)",
        "jurisdiction": "Statewide Law Enforcement & Emergency Response",
        "coverage_area": "All 44 LGAs of Kano State",
        "verification_status": "PLACEHOLDER"
    },
    {
        "id": "em_frsc_kano",
        "organization": "Federal Road Safety Corps (FRSC)",
        "unit_name": "Sector Command RS1.2 Kano",
        "phone_numbers": "122 (Toll Free), 0700-2255-3772 (Placeholder - To verify)",
        "jurisdiction": "Highway Safety, Accident Rescue, Highway Patrols",
        "coverage_area": "All Federal Highways (Zaria Rd, Katsina Rd, Maiduguri Rd, Hadejia Rd)",
        "verification_status": "PLACEHOLDER"
    },
    {
        "id": "em_karota_kano",
        "organization": "Kano Road Traffic Agency (KAROTA)",
        "unit_name": "Traffic Operations & Rapid Incident Desk",
        "phone_numbers": "08099900444 (Placeholder - To verify)",
        "jurisdiction": "Metropolitan Traffic Control, Keke Regulations, Breakdowns",
        "coverage_area": "Kano Metropolis (Fagge, Dala, Gwale, Municipal, Tarauni, Nasarawa)",
        "verification_status": "PLACEHOLDER"
    },
    {
        "id": "em_fire_kano",
        "organization": "Kano State Fire Service",
        "unit_name": "Central Emergency Operations Command",
        "phone_numbers": "08037000000, 07051122334 (Placeholder - To verify)",
        "jurisdiction": "Fire Rescue, Market Emergencies, Road Crash Extrication",
        "coverage_area": "All Metropolitan Markets and Districts",
        "verification_status": "PLACEHOLDER"
    }
]

def seed_database() -> Dict[str, int]:
    """Populates the database with the seed entities."""
    init_db()
    conn = get_connection()
    counts = {"locations": 0, "city_routes": 0, "motor_parks": 0, "operators": 0, "intercity_routes": 0, "emergency_contacts": 0}
    
    with conn:
        # 1. Locations
        for loc in LOCATIONS:
            conn.execute("""
                INSERT OR REPLACE INTO locations (
                    id, name, hausa_name, category, local_government, 
                    popular_landmarks, aliases, latitude, longitude, description
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                loc["id"], loc["name"], loc["hausa_name"], loc["category"],
                loc["local_government"], loc["popular_landmarks"], loc["aliases"],
                loc["latitude"], loc["longitude"], loc["description"]
            ))
            counts["locations"] += 1
            
        # 2. City Routes
        for cr in CITY_ROUTES:
            conn.execute("""
                INSERT OR REPLACE INTO city_routes (
                    id, origin_location_id, destination_location_id, transport_mode,
                    min_fare_ngn, max_fare_ngn, rush_hour_surge_pct, est_duration_min,
                    major_transfer_points, alternative_routes, safety_tips, time_advisory,
                    verification_status, source, last_verified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cr["id"], cr["origin_location_id"], cr["destination_location_id"], cr["transport_mode"],
                cr["min_fare_ngn"], cr["max_fare_ngn"], cr["rush_hour_surge_pct"], cr["est_duration_min"],
                cr["major_transfer_points"], cr["alternative_routes"], cr["safety_tips"], cr["time_advisory"],
                cr["verification_status"], cr["source"], cr["last_verified"]
            ))
            counts["city_routes"] += 1

        # 3. Motor Parks
        for mp in MOTOR_PARKS:
            conn.execute("""
                INSERT OR REPLACE INTO motor_parks (
                    id, name, hausa_name, location_id, primary_destinations,
                    operating_hours, facilities, safety_rating, verification_status,
                    source, last_verified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                mp["id"], mp["name"], mp["hausa_name"], mp["location_id"],
                mp["primary_destinations"], mp["operating_hours"], mp["facilities"],
                mp["safety_rating"], mp["verification_status"], mp["source"], mp["last_verified"]
            ))
            counts["motor_parks"] += 1

        # 4. Operators
        for op in OPERATORS:
            conn.execute("""
                INSERT OR REPLACE INTO operators (
                    id, name, tier, park_id, contact_phone, booking_type, fleet_types
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                op["id"], op["name"], op["tier"], op["park_id"],
                op["contact_phone"], op["booking_type"], op["fleet_types"]
            ))
            counts["operators"] += 1

        # 5. Intercity Routes
        for ir in INTERCITY_ROUTES:
            conn.execute("""
                INSERT OR REPLACE INTO intercity_routes (
                    id, origin_park_id, destination_city, operator_id, service_tier,
                    min_fare_ngn, max_fare_ngn, est_travel_hours, departure_schedule,
                    vehicle_type, route_corridor, security_checkpoints, pre_trip_checklist,
                    verification_status, source, last_verified
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ir["id"], ir["origin_park_id"], ir["destination_city"], ir["operator_id"],
                ir["service_tier"], ir["min_fare_ngn"], ir["max_fare_ngn"], ir["est_travel_hours"],
                ir["departure_schedule"], ir["vehicle_type"], ir["route_corridor"],
                ir["security_checkpoints"], ir["pre_trip_checklist"], ir["verification_status"],
                ir["source"], ir["last_verified"]
            ))
            counts["intercity_routes"] += 1

        # 6. Emergency Contacts
        for em in EMERGENCY_CONTACTS:
            conn.execute("""
                INSERT OR REPLACE INTO emergency_contacts (
                    id, organization, unit_name, phone_numbers, jurisdiction,
                    coverage_area, verification_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                em["id"], em["organization"], em["unit_name"], em["phone_numbers"],
                em["jurisdiction"], em["coverage_area"], em["verification_status"]
            ))
            counts["emergency_contacts"] += 1

        # 7. Sample Registered Drivers
        SAMPLE_DRIVERS = [
            ("DRV-KN-0101", "Malam Aminu Bello", "08031234567", "Adaidaita Sahu (Keke)", "KMC-492-AA", "KAROTA/2026/9102", "Bata Junction Station", "NIN-89320194821", "08029988776", "active", "2026-11-01 08:30:00"),
            ("DRV-KN-0102", "Kabir Usman", "08149876543", "Motorcycle Dispatch", "TRN-102-XB", "KANO-DSP-441", "Kantin Kwari Delivery Hub", "NIN-44582910394", "08034455667", "active", "2026-11-02 09:15:00"),
            ("DRV-KN-0103", "Sani Aliyu", "07065544332", "Danfo Minibus", "FGG-821-KN", "NURTW/FGG/552", "Kofar Ruwa to Dawanau Link", "NIN-29485019283", "08051239874", "active", "2026-11-03 11:00:00"),
            ("DRV-KN-0104", "Ibrahim Tanko", "08092233445", "Interstate Sienna", "DAL-338-AB", "NURTW/ZARIA-RD/104", "Unguwa Uku Motor Park", "NIN-99482019485", "08023344556", "active", "2026-11-04 14:20:00")
        ]
        counts["registered_drivers"] = 0
        for d in SAMPLE_DRIVERS:
            conn.execute("""
                INSERT OR REPLACE INTO registered_drivers (
                    id, full_name, phone_number, vehicle_type, plate_number,
                    union_or_badge_no, primary_park_or_base, nin_number,
                    emergency_contact, status, registered_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, d)
            counts["registered_drivers"] += 1

        # 8. Sample Registered Passengers
        SAMPLE_PASSENGERS = [
            ("PSG-KN-0201", "Aisha Mohammed", "08123344556", "aisha.m@buk.edu.ng", "Gwale (BUK Staff Quarters)", "BUK New Campus to Sabon Gari Bata", "Dr. Aminu Mohammed", "08037788990", "2026-11-02 10:00:00"),
            ("PSG-KN-0202", "Usman Garba", "08034455667", "usman.garba@kwari.ng", "Fagge Central", "Kantin Kwari to Dawanau Grain Hub", "Hajiya Fatima Garba", "08021122334", "2026-11-03 12:30:00"),
            ("PSG-KN-0203", "Chinedu Okafor", "08056677889", "chinedu.o@kano.biz", "Sabon Gari (France Road)", "Sabon Gari to MAKIA Airport & Abuja", "Mrs. Mary Okafor", "08098877665", "2026-11-04 16:45:00")
        ]
        counts["registered_passengers"] = 0
        for p in SAMPLE_PASSENGERS:
            conn.execute("""
                INSERT OR REPLACE INTO registered_passengers (
                    id, full_name, phone_number, email, residential_area,
                    frequent_route, emergency_contact_name, emergency_contact_phone,
                    registered_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, p)
            counts["registered_passengers"] += 1

        # 9. Sample Registered Waybills
        SAMPLE_WAYBILLS = [
            ("WB-KN-0301", "GSL-WB-5011", "interstate_waybill", "Alhaji Musa Textiles", "08035544332", "Shop 42, Ibrahim Taiwo Rd, Kantin Kwari", "Chief Emeka Obi", "08027788991", "Plaza 5, Wuse 2, Abuja", "Abuja", "Fabrics & Textiles", 14.5, 350000, 0, "express", 5500, "Interstate Sienna Express (Ibrahim Tanko)", "Abuja Distribution Terminal", "delivered", "High-grade traditional brocade bundles for wedding.", "2026-11-04 07:30:00"),
            ("WB-KN-0302", "GSL-WB-5012", "city_courier", "Hauwa S. BUK", "08145566778", "BUK New Campus Library Complex", "Mal. Salisu Bello", "08089900112", "Ministry of Education, Audu Bako Secretariat", "Kano", "Documents & Electronics", 2.0, 75000, 1, "express", 1250, "Dispatch Rider Kabir (TRN-102-XB)", "Kano Central Dispatch Hub", "in_transit", "Handle with care - contains fragile external storage.", "2026-11-05 10:15:00"),
            ("WB-KN-0303", "GSL-WB-5013", "interstate_waybill", "Dawanau Agro Exporters", "08061122334", "Warehouse 8, Dawanau Grains Market", "Oluwaseun Adeleke", "08039988776", "Idumota Agro Mart, Lagos Island", "Lagos", "Foodstuff & Grains", 25.0, 180000, 0, "standard", 9500, "Luxury Bus Cargo Terminal (New Road)", "Sabon Gari Luxury Bus Terminal", "received_at_hub", "Union baggage seal #49201 applied.", "2026-11-05 13:00:00")
        ]
        counts["registered_waybills"] = 0
        for w in SAMPLE_WAYBILLS:
            conn.execute("""
                INSERT OR REPLACE INTO registered_waybills (
                    id, tracking_code, service_type, sender_name, sender_phone,
                    pickup_address, receiver_name, receiver_phone, delivery_address,
                    destination_city, package_category, weight_kg, declared_value_ngn,
                    is_fragile, speed_tier, delivery_fee_ngn, assigned_operator_or_driver,
                    current_hub, status, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, w)
            counts["registered_waybills"] += 1
            
            # Seed tracking events for sample waybills
            conn.execute("""
                INSERT OR REPLACE INTO waybill_tracking_events (
                    id, waybill_id, status, location, description, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (f"EVT-{w[0]}-1", w[0], "registered", w[17], "Consignment registered and logged in GoSafe&Lux system.", w[20]))
            
            if w[18] in ["received_at_hub", "in_transit", "delivered"]:
                conn.execute("""
                    INSERT OR REPLACE INTO waybill_tracking_events (
                        id, waybill_id, status, location, description, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (f"EVT-{w[0]}-2", w[0], "received_at_hub", w[17], "Package arrived and sorted at dispatch terminal.", w[20]))
            if w[18] in ["in_transit", "delivered"]:
                conn.execute("""
                    INSERT OR REPLACE INTO waybill_tracking_events (
                        id, waybill_id, status, location, description, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (f"EVT-{w[0]}-3", w[0], "in_transit", w[17], f"En route to destination with carrier: {w[16]}.", w[20]))
            if w[18] == "delivered":
                conn.execute("""
                    INSERT OR REPLACE INTO waybill_tracking_events (
                        id, waybill_id, status, location, description, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (f"EVT-{w[0]}-4", w[0], "delivered", w[8], "Delivered and signed by consignee.", w[20]))

    conn.close()
    return counts

if __name__ == "__main__":
    res = seed_database()
    print("Database successfully seeded with entities:", res)
