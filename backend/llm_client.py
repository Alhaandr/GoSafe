"""Open-weight LLM Client & Local Grounded Generator for GoSafe&Lux."""

import json
import time
from typing import Any, Dict, Optional
import httpx

from backend.config import settings
from backend.prompts import SYSTEM_PROMPT, build_rag_prompt

class LLMClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.default_model = settings.DEFAULT_LLM_MODEL
        self.fallback_model = settings.FALLBACK_LLM_MODEL
        self.timeout = settings.LLM_TIMEOUT_SECONDS
        self._ollama_available: Optional[bool] = None
        self._last_checked: float = 0.0

    def is_ollama_available(self) -> bool:
        """Check if local Ollama daemon is reachable."""
        if not settings.ENABLE_OLLAMA:
            return False

        now = time.time()
        if self._ollama_available is not None and (now - self._last_checked < 15.0):
            return self._ollama_available

        try:
            with httpx.Client(timeout=0.4) as client:
                res = client.get(f"{self.base_url}/api/tags")
                self._ollama_available = (res.status_code == 200)
        except Exception:
            self._ollama_available = False

        self._last_checked = now
        return self._ollama_available

    def generate_response(
        self,
        query: str,
        retrieval_data: Dict[str, Any],
        detected_lang: str = "english",
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate response via Ollama if enabled/available, otherwise use local deterministic grounded generator."""
        model_name = model or self.default_model
        context_str = retrieval_data.get("context_str", "")
        mode = retrieval_data.get("mode", "city")
        found = retrieval_data.get("found", False)

        # Check Ollama availability if enabled
        if self.is_ollama_available():
            prompt = build_rag_prompt(
                query=query,
                context_str=context_str,
                mode=mode,
                detected_lang=detected_lang
            )
            try:
                payload = {
                    "model": model_name,
                    "prompt": prompt,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                    "options": {
                        "temperature": settings.LLM_TEMPERATURE,
                        "top_p": 0.9,
                        "num_predict": 512
                    }
                }
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(f"{self.base_url}/api/generate", json=payload)
                    if response.status_code == 200:
                        data = response.json()
                        return {
                            "response": data.get("response", "").strip(),
                            "model_used": model_name,
                            "engine": "ollama",
                            "grounded": found
                        }
            except Exception:
                pass

        # Grounded Local Synthesizer Fallback
        fallback_text = self._synthesize_grounded_answer(
            query=query,
            retrieval_data=retrieval_data,
            detected_lang=detected_lang
        )
        return {
            "response": fallback_text,
            "model_used": "gosafe-grounded-synthesizer",
            "engine": "deterministic_local_grounding",
            "grounded": found
        }

    def _synthesize_grounded_answer(
        self,
        query: str,
        retrieval_data: Dict[str, Any],
        detected_lang: str
    ) -> str:
        """Deterministic, grounded synthesis when Ollama is offline or in test environments."""
        found = retrieval_data.get("found", False)
        routes = retrieval_data.get("routes", [])
        mode = retrieval_data.get("mode", "city")
        
        # 1. Refusal when data is absent
        if not found or not routes:
            if detected_lang == "hausa":
                return (
                    "Ba mu da ingantaccen bayani kan wannan hanyar ko kudin mota a yanzu a cikin tsarinmu.\n\n"
                    "Shawara: Zaka iya tambayar direban Keke (Adaidaita Sahu) ko kuma shugaban tasha a tashar kusa da kai.\n"
                    "Idan kuma kana son taimakawa, zaka iya danna 'Aiko da Gyara' don turo mana ainihin kudin da aka biya."
                )
            elif detected_lang == "pidgin":
                return (
                    "We never get verified fare or route info for this trip inside our system yet.\n\n"
                    "Advice: Abeg ask nearest Keke driver or check with the motor park union desk near you.\n"
                    "You fit also click 'Report a Correction' make you help other travelers with the current price."
                )
            else:
                return (
                    "We do not have verified fare or route data for this trip in our system yet.\n\n"
                    "Recommendation: Please verify with local Adaidaita Sahu drivers or check directly with the nearest motor park union office.\n"
                    "You can also use the 'Report a Correction' button to submit current fares and help other commuters."
                )

        # 2. Grounded Answer for Courier & Waybill Delivery
        if mode == "courier":
            r = routes[0]
            origin = r.get("origin_name", "Kano Central")
            dest = r.get("dest_name", "Destination")
            mode_name = r.get("transport_mode", "Dispatch Courier")
            min_fare = r.get("min_fare_ngn", 600)
            max_fare = r.get("max_fare_ngn", 1200)
            transfer = r.get("major_transfer_points", "Kano Dispatch Hub")
            safety = r.get("safety_tips", "Ensure driver has verified GoSafe&Lux ID.")
            advisory = r.get("time_advisory", "Active during daylight hours.")

            if detected_lang == "hausa":
                return (
                    f"Aika Kayan Waybill / Courier: Daga {origin} zuwa {dest}\n"
                    f"- Hanyar Aikawa: {mode_name}\n"
                    f"- Kimanin Kudin Aikawa: Tsakanin ₦{min_fare:,} zuwa ₦{max_fare:,} (Dangane da nauyi da gaggawa)\n"
                    f"- Wajen Tura Kaya / Tasha: {transfer}\n"
                    f"- Shawarar Lokaci: {advisory}\n"
                    f"- Shawarar Tsaro: {safety}\n\n"
                    f"Shawarar GoSafe: Zaka iya amfani da shafin 'Courier & Delivery' a cikin manhaja don kiyasta kudin aikawa, yin rajistar waybill, ko bibiyar kaya da lambar tracking."
                )
            elif detected_lang == "pidgin":
                return (
                    f"Courier & Waybill Delivery: From {origin} to {dest}\n"
                    f"- Delivery Method: {mode_name}\n"
                    f"- Estimated Delivery Fee: ₦{min_fare:,} - ₦{max_fare:,} (Based on parcel weight & speed)\n"
                    f"- Dispatch Hub / Terminal: {transfer}\n"
                    f"- Schedule Advisory: {advisory}\n"
                    f"- Safety Rule: {safety}\n\n"
                    f"Tip: You fit use our 'Courier & Delivery' tab to calculate exact fees, book dispatch, and track your waybill."
                )
            else:
                return (
                    f"Courier & Waybill Delivery: From {origin} to {dest}\n"
                    f"- Delivery Service: {mode_name}\n"
                    f"- Estimated Delivery Fee: ₦{min_fare:,} - ₦{max_fare:,} (Dependent on weight, fragility & speed tier)\n"
                    f"- Dispatch Hub & Departure Park: {transfer}\n"
                    f"- Time Advisory: {advisory}\n"
                    f"- Safety & Verification: {safety}\n\n"
                    f"Notice: You can calculate exact rates, book parcel dispatch, register a waybill, and track delivery live using the 'Courier & Delivery' tab in the app."
                )

        # 3. Grounded Answer for City Routes
        if mode == "city":
            r = routes[0]
            origin = r.get("origin_name", "Origin")
            origin_hausa = r.get("origin_hausa", "")
            dest = r.get("dest_name", "Destination")
            dest_hausa = r.get("dest_hausa", "")
            mode_name = r.get("transport_mode", "keke")
            min_fare = r.get("min_fare_ngn", 0)
            max_fare = r.get("max_fare_ngn", 0)
            surge = r.get("rush_hour_surge_pct", 25)
            duration = r.get("est_duration_min", 20)
            transfer = r.get("major_transfer_points", "Direct")
            safety = r.get("safety_tips", "Stay alert.")
            advisory = r.get("time_advisory", "Travel during daylight.")
            status = r.get("verification_status", "PLACEHOLDER")
            verified_date = r.get("last_verified", "2026-11-01")

            mode_labels = {
                "keke": "Adaidaita Sahu (Keke)",
                "shared_bus": "Danfo Bus",
                "taxi": "Town Taxi",
                "walk": "Tafiyar Kasa (Walking)"
            }
            display_mode = mode_labels.get(mode_name, mode_name)

            if detected_lang == "hausa":
                return (
                    f"Hanyar Tafiya: Daga {origin_hausa or origin} zuwa {dest_hausa or dest}\n"
                    f"- Abin Hawa: {display_mode}\n"
                    f"- Kimanin Kudin Mota: Tsakanin ₦{min_fare:,} zuwa ₦{max_fare:,} (A lokutan cunkoso na safe ko yamma yana iya karuwa da kusan +{surge}%)\n"
                    f"- Tsawon Lokaci: Kimanin mintuna {duration}\n"
                    f"- Hanyar Bi / Wajen Sauka: {transfer}\n"
                    f"- Shawarar Lokaci: {advisory}\n"
                    f"- Tsaron Ka: {safety}\n\n"
                    f"Bayani: Wannan kiyasin {status} ne daga binciken {verified_date}. Kudin na iya canzawa dangane da yarjejeniya da direba."
                )
            elif detected_lang == "pidgin":
                return (
                    f"Trip Route: From {origin} to {dest}\n"
                    f"- Transport Mode: {display_mode}\n"
                    f"- Estimated Fare Range: Between ₦{min_fare:,} and ₦{max_fare:,} (During rush hour fit add like +{surge}%)\n"
                    f"- Estimated Time: About {duration} minutes\n"
                    f"- Where to Board / Transfer: {transfer}\n"
                    f"- Traffic Notice: {advisory}\n"
                    f"- Safety Tip: {safety}\n\n"
                    f"Notice: This fare na {status} based on {verified_date} data. Make you negotiate well with driver."
                )
            else:
                return (
                    f"Route Details: From {origin} to {dest}\n"
                    f"- Transport Mode: {display_mode}\n"
                    f"- Estimated Fare Range: ₦{min_fare:,} - ₦{max_fare:,} (May increase by ~{surge}% during peak rush hours or rain)\n"
                    f"- Estimated Travel Time: ~{duration} minutes\n"
                    f"- Transfer & Boarding: {transfer}\n"
                    f"- Time Advisory: {advisory}\n"
                    f"- Safety Guidance: {safety}\n\n"
                    f"Status: {status} (Survey date: {verified_date}). Fares are approximate and subject to negotiation."
                )

        # 3. Grounded Answer for Travel / Intercity
        dest_city = routes[0].get("destination_city", "Intercity")
        safe_opt = next((r for r in routes if r.get("service_tier") == "Safe"), None)
        lux_opt = next((r for r in routes if r.get("service_tier") == "Lux"), None)

        if detected_lang == "hausa":
            text = f"Tafiya Daga Kano Zuwa {dest_city}:\n\n"
            if safe_opt:
                text += (
                    f"Zabi na 1: 'Safe' (Tashar Union / Kudin Sauki)\n"
                    f"- Tasha: {safe_opt.get('park_name')} ({safe_opt.get('park_hausa', '')})\n"
                    f"- Nau'in Mota: {safe_opt.get('vehicle_type')}\n"
                    f"- Kudin Mota: Tsakanin ₦{safe_opt.get('min_fare_ngn'):,} zuwa ₦{safe_opt.get('max_fare_ngn'):,}\n"
                    f"- Lokacin Tafiya: Kimanin sa'o'i {safe_opt.get('est_travel_hours')}\n"
                    f"- Lokacin Tashi: {safe_opt.get('departure_schedule')}\n"
                    f"- Shawarar Tsaro: {safe_opt.get('pre_trip_checklist')}\n\n"
                )
            if lux_opt:
                text += (
                    f"Zabi na 2: 'Lux' (Motar Alfarma / Kwanciyar Hankali)\n"
                    f"- Kamfani / Tasha: {lux_opt.get('operator_name')} ({lux_opt.get('park_name')})\n"
                    f"- Nau'in Mota: {lux_opt.get('vehicle_type')}\n"
                    f"- Kudin Mota: Tsakanin ₦{lux_opt.get('min_fare_ngn'):,} zuwa ₦{lux_opt.get('max_fare_ngn'):,}\n"
                    f"- Lokacin Tafiya: Kimanin sa'o'i {lux_opt.get('est_travel_hours')}\n"
                    f"- Lokacin Tashi: {lux_opt.get('departure_schedule')}\n"
                    f"- Shirin Tafiya: {lux_opt.get('pre_trip_checklist')}\n\n"
                )
            text += "Shawara: Zabi tafiyar safiya, rubuta cikakken suna a takardar fasinja (manifest), sannan ka tura wa iyali bayanin tafiyarka."
            return text
        else:
            text = f"Intercity Travel from Kano to {dest_city}:\n\n"
            if safe_opt:
                text += (
                    f"Option A: 'Safe' Tier (Budget & Reliable Union Vehicles)\n"
                    f"- Departure Park: {safe_opt.get('park_name')}\n"
                    f"- Operator: {safe_opt.get('operator_name', 'NURTW Union')}\n"
                    f"- Vehicle Type: {safe_opt.get('vehicle_type')}\n"
                    f"- Estimated Fare: ₦{safe_opt.get('min_fare_ngn'):,} - ₦{safe_opt.get('max_fare_ngn'):,}\n"
                    f"- Travel Duration: ~{safe_opt.get('est_travel_hours')} hours\n"
                    f"- Departure Time: {safe_opt.get('departure_schedule')}\n"
                    f"- Pre-trip Checklist: {safe_opt.get('pre_trip_checklist')}\n\n"
                )
            if lux_opt:
                text += (
                    f"Option B: 'Lux' Tier (Executive AC Coach & Premium Comfort)\n"
                    f"- Departure Terminal: {lux_opt.get('park_name')}\n"
                    f"- Operator: {lux_opt.get('operator_name')}\n"
                    f"- Vehicle Type: {lux_opt.get('vehicle_type')}\n"
                    f"- Estimated Fare: ₦{lux_opt.get('min_fare_ngn'):,} - ₦{lux_opt.get('max_fare_ngn'):,}\n"
                    f"- Travel Duration: ~{lux_opt.get('est_travel_hours')} hours\n"
                    f"- Departure Schedule: {lux_opt.get('departure_schedule')}\n"
                    f"- Pre-trip Checklist: {lux_opt.get('pre_trip_checklist')}\n\n"
                )
            text += "Pre-Trip Safety Notice: Always choose morning departures, enter your correct details on the passenger manifest, and share live location with family."
            return text

llm_client = LLMClient()
