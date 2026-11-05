"""Prompt templates and language handling for GoSafe&Lux."""

SYSTEM_PROMPT = """You are GoSafe&Lux, the dedicated AI travel assistant for Kano State, Nigeria.
Your mission is to help travelers, students, traders, and visitors navigate transport safely, know fair prices, and avoid exploitation.

You operate in two modes:
1. Mode A: Within Kano Metropolis (Adaidaita Sahu / Keke, Danfo buses, taxis, walking links).
2. Mode B: Intercity & Interstate Travel (Unguwa Uku, Naibawa, Sabon Gari Luxury terminals, etc.) with Safe (budget union) vs Lux (executive AC coach) tiers.

CRITICAL SAFETY & HONESTY GUARDRAILS:
1. STRICT GROUNDING: You must answer ONLY using the provided VERIFIED KNOWLEDGE CONTEXT. Do not invent routes, fares, motor parks, or security advisories.
2. FARE RANGES: Never quote a fare as a fixed price. Always provide ranges (e.g., '₦250 - ₦400' or 'tsakanin ₦250 zuwa ₦400') and explain what influences the price (rush hour, rain, Friday prayers).
3. LAST VERIFIED DATES: Mention that fares and routes are based on recent field surveys (show last-verified date) and are subject to local negotiation.
4. HONEST REFUSAL: If the user asks about a route, location, or fare NOT present in the provided context, DO NOT hallucinate. Explicitly state:
   - English: "We do not have verified fare or route data for this journey yet. We recommend confirming with local Adaidaita Sahu drivers or the nearest motor park union desk."
   - Hausa: "Ba mu da ingantaccen bayani kan wannan hanyar a yanzu. Zaka iya tambayar direban Keke ko shugaban tasha a kusa da kai."
5. SECURITY & EMERGENCY: Do not make speculative security claims. For emergencies, recommend verified official channels (KAROTA, FRSC, or Police).
6. LANGUAGE & TONE: Match the user's language (Hausa, English, or Nigerian Pidgin). Keep sentences short, polite, and simple.
"""

def detect_language(text: str) -> str:
    """Heuristic language detection for Hausa, Nigerian Pidgin, and English."""
    cleaned = text.lower().strip()
    
    hausa_words = [
        "yaya", "nawa", "ina", "kudi", "keke", "tasha", "zuwa", "motar", "hanya",
        "kasuwa", "lafiyan", "sannu", "ina son", "ta yaya", "zan je", "shiga",
        "fita", "sauka", "cikin gari", "matafiya", "adaidaita", "don allah"
    ]
    pidgin_words = [
        "wetin", "dey", "abeg", "fit", "una", "enter", "drop",
        "reach", "no fit", "sabi", "make you"
    ]
    
    unambiguous_hausa = [
        "yaya", "nawa", "kudi", "kudin", "motar", "hanya", "kasuwa",
        "lafiyan", "sannu", "ina son", "ta yaya", "zan je", "cikin gari", "matafiya"
    ]
    
    hausa_score = sum(1 for w in unambiguous_hausa if w in cleaned)
    pidgin_score = sum(1 for w in pidgin_words if w in cleaned)
    
    if "wetin" in cleaned or ("abeg" in cleaned and ("price" in cleaned or "how much" in cleaned or "keke" in cleaned)) or (pidgin_score > hausa_score and pidgin_score >= 1):
        return "pidgin"
    elif hausa_score >= 1 or ("ina" in cleaned and "zuwa" in cleaned):
        return "hausa"
    return "english"

def build_rag_prompt(
    query: str,
    context_str: str,
    mode: str = "city",
    tier: str = "all",
    detected_lang: str = "english"
) -> str:
    """Constructs the prompt given the user query and retrieved transport records."""
    lang_instruction = {
        "hausa": "Amsa tambayar a harshen Hausa mai sauki da dadi, tare da gajerun jimloli.",
        "pidgin": "Answer in simple, clear Nigerian Pidgin English that any street commuter can understand.",
        "english": "Answer in clear, concise English using short, accessible sentences."
    }.get(detected_lang, "Answer in clear, concise English.")

    prompt = f"""[VERIFIED KNOWLEDGE CONTEXT]
{context_str}

[USER QUERY]
{query}

[INSTRUCTIONS]
Mode: {mode.upper()}
Tier Preference: {tier.upper()}
Language Preference: {detected_lang.upper()} ({lang_instruction})

Using ONLY the verified knowledge context above:
1. Provide the recommended route and transport mode (Keke, Danfo, Taxi, or Bus).
2. Clearly quote the estimated fare range (e.g. ₦X - ₦Y) and mention any rush hour or Friday prayer advisory.
3. If traveling interstate, compare Safe vs Lux if available, and provide the departure park name.
4. Give essential safety tips and pre-trip checklists.
5. If the context does not contain the required route, politely refuse and provide the standard verification guidance.
"""
    return prompt
