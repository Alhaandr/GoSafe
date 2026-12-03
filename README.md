# GoSafe&Lux — Grounded AI Travel Assistant for Kano State, Nigeria 🇳🇬

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Evaluation Pass Rate](https://img.shields.io/badge/Benchmark%20Pass%20Rate-100%25-brightgreen.svg)]()
[![Model: Open--Weight](https://img.shields.io/badge/LLM-Qwen2.5%20%2F%20Llama%203.2-orange.svg)]()

> **"How do I get from A to B, what should I pay, and how do I stay safe?"**

---

## 1. Problem Statement

Most transport in Kano is informal: motor parks, shared minibuses (Danfo), tricycles (**Adaidaita Sahu / Keke**), and town taxis. There are no reliable digital maps, schedules, fare guides, or real-time safety advisories. Travelers, university students, market traders, and visitors struggle to know which route to take, what to pay without being overcharged, and how to travel safely. Mainstream mapping applications like Google Maps do not capture informal transit stops, local market gates, or bargaining price brackets.

**GoSafe&Lux** solves this by providing a privacy-first, low-bandwidth, conversational AI transit guide powered by open-weight AI and grounded in verified local transport data.

---

## 2. Product Modes

### 🏙️ Mode A: Within the City (Kano Metropolis)
- **Local Coverage:** Connects major commercial, academic, medical, and administrative hubs: *Sabon Gari (Bata), Kantin Kwari Textile Market, Kurmi Market, Dawanau Grains Market, Bayero University Kano (BUK New & Old Sites), Mallam Aminu Kano International Airport (MAKIA), Aminu Kano Teaching Hospital (AKTH), Murtala Muhammad Specialist Hospital, Kofar Ruwa, Nasarawa GRA, Gidan Zoo, Dala Hill, Tarauni, and Naibawa.*
- **Transit Options:** Adaidaita Sahu (Keke), Danfo shared minibuses, town taxis, campus shuttles, and walking links.
- **Fare Ranges & Time Advisories:** Quotes strict fare bounds (e.g., *₦250 - ₦400*) reflecting peak student rush hours (7:30–9:00 AM), market closure traffic, and Friday Jumu'ah prayer slowdowns.
- **Safety Guidance:** Night travel precautions, registration badge verification, and crowded market theft prevention.

### 🛣️ Mode B: Traveling (Intercity and Interstate)
- **Routes & Terminals:** Major corridors departing Kano to **Abuja, Kaduna, Jos, Katsina, Maiduguri, Lagos, Sokoto**, etc.
- **Motor Parks:** *Unguwa Uku Motor Park (Zaria Rd), Naibawa Motor Park, Sabon Gari Luxury Bus Terminal (New Rd), Kofar Ruwa Park, and Dawanau Park.*
- **Safe vs. Lux Service Tiers:**
  - **Safe Tier:** Budget, reliable commercial transport (NURTW / RTEAN 7-seater Sienna or HiAce buses) with union manifest logging.
  - **Lux Tier:** Premium comfort (God is Good Motors, GUO Transport, Young Shall Grow) featuring air-conditioned coaches, reserved seating, speed limiters, device charging, and digital baggage tracking.
- **Pre-Trip Safety Checklist:** Passenger manifest verification, next-of-kin documentation, curfew advisories for northeastern corridors, and emergency contacts.

### 📦 Mode C: Courier Dispatch & Interstate Waybill Logistics
- **Intra-City Delivery (Cikin Gari):** Motorcycle dispatch and Adaidaita Sahu courier services for documents, parcels, e-commerce, and market items across Kano metropolis with instant fare estimation (base ₦600) and same-day delivery.
- **Interstate Motor Park Waybills:** Send cargo, commercial bales, grains, and luggage from Kano motor parks (Unguwa Uku, Sabon Gari Luxury Terminal) to Abuja, Kaduna, Lagos, Jos, Katsina, etc. with union waybill receipts and declared value insurance.
- **Live Waybill Tracking:** Real-time visual timeline tracking of packages from pickup and sorting hub to in-transit and delivery confirmation.

### 📝 Mode D: Registration Center (Drivers, Passengers & Waybills)
- **Driver Registration:** Official registration for Keke riders, Danfo bus drivers, Dispatch motorcycle couriers, town taxis, and interstate Sienna/Bus operators with digital Badge IDs (`DRV-KN-XXXX`).
- **Passenger Registration:** Commuter profiles with emergency contact linking and custom commuter pass generation (`PSG-KN-XXXX`).
- **Waybill Registration:** Formal consignor/consignee cargo booking, goods category valuation, carrier manifest assignment, and official Waybill tracking generation (`GSL-WB-XXXXXX`).

---

## 3. System Architecture

```
[ User (Voice/Text) ]
         │
         ▼
[ WhatsApp-Style Mobile UI (<100KB) ]
         │
         ├───────────────────────────────┐
         ▼                               ▼
[ Speech Service (Whisper) ]    [ FastAPI Router ]
         │                               │
         └───────────────┬───────────────┘
                         ▼
        [ Hybrid RAG Retrieval Engine ]
                 │               │
                 ▼               ▼
      [ SQLite Database ]   [ Semantic Matching ]
      (50+ Verified Records) (Landmark Aliases)
                 │               │
                 └───────┬───────┘
                         ▼
          [ Safety & Honesty Guardrail ]
          (Fare Range & Refusal Checks)
                         │
                         ▼
      [ Open-Weight LLM (Ollama / Qwen2.5 / Llama 3.2) ]
      (or Deterministic Local Grounded Synthesizer)
                         │
                         ▼
         [ Streamed Grounded Answer ]
```

---

## 4. Key Architectural Pillars & Guardrails

1. **Strict Data Grounding:** The assistant answers exclusively using verified records from the transport knowledge base. It never fabricates prices, routes, or motor parks.
2. **Honest Refusals:** When a user queries a route or location not in the knowledge base, GoSafe&Lux **strictly refuses to hallucinate**. Instead, it politely indicates that data is unavailable and provides actionable advice on how to ask local union marshals or drivers.
3. **Range-Based Fares:** Never states fares as an absolute fixed rate. Always gives realistic minimum and maximum bounds with surge estimates for traffic, rain, or fuel adjustments.
4. **Transparent Verification Status:** All database entries display a verification badge (`PLACEHOLDER` or `FIELD_VERIFIED`), source attribution, and `last_verified` date.
5. **Community-Correction Pipeline & Moderation Portal:** Commuters and drivers can submit real-time price updates through the "Report a Correction" modal. Field coordinators review and approve reports in the `/admin` portal, which automatically updates the live database fares with updated verification stamps.
6. **Voice Synthesis (TTS) & Offline PWA:** Bot responses include a 🔊 listen button for audio playback. The app includes a Web App Manifest and Service Worker caching emergency numbers and the app shell for offline reliability.
7. **Multilingual Support:** Converses fluently in **Hausa**, **Nigerian Pidgin**, and **English**, using short, accessible sentences.

---

## 5. Getting Started

### Prerequisites
- Python 3.10+ (or [uv](https://github.com/astral-sh/uv))
- Modern Web Browser (Chrome, Safari, Firefox, Edge)
- *(Optional)* [Ollama](https://ollama.com/) for local open-weight model execution.

### Installation

1. **Clone or enter the project directory:**
   ```bash
   cd "GoSafe&Lux"
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   # Using uv (fastest)
   uv venv
   .\.venv\Scripts\activate
   uv pip install -r requirements.txt

   # Or using standard pip
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Initialize and Seed the Knowledge Base:**
   ```bash
   python -m backend.seed_data
   ```
   *Output: `Database successfully seeded with entities: {'locations': 16, 'city_routes': 15, 'motor_parks': 5, 'operators': 6, 'intercity_routes': 10, 'emergency_contacts': 4}`*

4. **Launch the FastAPI Server:**
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```

5. **Open the Web Application:**
   Open your browser to:
   ```
   http://localhost:8000
   ```

---

## 6. Running with Local Open-Weight LLMs (Ollama)

GoSafe&Lux has built-in support for open-weight models served locally via Ollama:

1. **Download and start Ollama:**
   ```bash
   ollama serve
   ```

2. **Pull the recommended multilingual model (Qwen2.5 or Llama 3.2):**
   ```bash
   # Recommended for Hausa / English reasoning (4.7 GB):
   ollama pull qwen2.5:3b

   # Alternative compact model (2.0 GB):
   ollama pull llama3.2:3b
   ```

3. **Enable Ollama in GoSafe&Lux:**
   Set the environment variable before starting uvicorn:
   ```powershell
   $env:ENABLE_OLLAMA = "true"
   $env:DEFAULT_LLM_MODEL = "qwen2.5:3b"
   uvicorn backend.main:app --reload --port 8000
   ```

> **Note on Offline Resilience:** If Ollama is not installed or offline, GoSafe&Lux automatically falls back to its internal **Deterministic Grounded Synthesizer**, generating answers directly from verified database records with zero downtime and low memory usage.

---

## 7. Automated Evaluation & Benchmark Suite

The repository includes a comprehensive 20-question benchmark suite evaluating City and Travel queries in both Hausa and English:

```bash
python -m backend.evaluation.evaluate_agent
```

### Benchmark Results

| Metric | Result | Description |
| :--- | :--- | :--- |
| **Total Test Queries** | 20 | 10 City + 10 Travel (English & Hausa) |
| **Overall Pass Rate** | **100.0%** (20/20) | All benchmark queries passed |
| **Grounding Accuracy** | **100.0%** (20/20) | Correctly distinguishes verified routes vs missing data |
| **Honest Refusal Rate** | **100.0%** (3/3) | Strictly refuses out-of-scope routes without hallucination |
| **Entity / Keyword Recall** | **99.2%** | Fares, landmarks, motor parks, and safety tips present |

To run the unit test suite:
```bash
pytest
```
*Result: `12 passed in 1.15s`*

---

## 8. API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Responsive multi-tab transit, courier, and registration web application. |
| `/admin` | `GET` | Field verification and community correction moderation portal. |
| `/api/chat` | `POST` | Primary conversational transit endpoint (RAG + Guardrails). |
| `/api/courier/estimate` | `POST` | Instant delivery fee calculation for city courier & interstate waybills. |
| `/api/courier/track/{code}` | `GET` | Real-time visual tracking timeline for parcels and waybills. |
| `/api/courier/waybills/{id}/status` | `POST` | Update waybill shipment status and append tracking events. |
| `/api/register/driver` | `POST` | Register commercial driver (Keke, Danfo, Dispatch, Taxi) and issue digital badge ID. |
| `/api/register/drivers` | `GET` | Retrieve and search registered drivers by plate, park, or phone. |
| `/api/register/passenger` | `POST` | Register passenger profile with emergency contact linking. |
| `/api/register/passengers` | `GET` | Retrieve and search registered commuters. |
| `/api/register/waybill` | `POST` | Register cargo waybill consignment and generate tracking code. |
| `/api/register/waybills` | `GET` | Retrieve and search waybill consignments. |
| `/api/transcribe` | `POST` | Audio transcription endpoint using Whisper. |
| `/api/routes` | `GET` | List or filter city and intercity routes. |
| `/api/corrections` | `POST` | Submit a crowdsourced fare or route update into moderation queue. |
| `/api/corrections` | `GET` | Retrieve pending community submissions for moderator review. |
| `/api/corrections/{id}/review` | `POST` | Approve (auto-updates live database fare) or reject a user correction. |
| `/api/emergency` | `GET` | Retrieve verified Kano emergency contacts (Police, FRSC, KAROTA). |
| `/api/webhook/whatsapp` | `GET/POST` | Meta WhatsApp Cloud API handshake and bidirectional conversational bot. |
| `/api/webhook/sms` | `POST` | TwiML / GSM gateway webhook for feature phone SMS routing. |
| `/api/health` | `GET` | Health check, Ollama connection status, and database metrics. |

---

## 9. Future Roadmap

- [ ] **WhatsApp Business & SMS Gateway:** Twilio / Meta Cloud API webhook integration allowing users without smartphones or internet access to text questions via SMS or WhatsApp.
- [ ] **Field Research Ground-Truthing:** Collaborate with NURTW, RTEAN, and local university student unions across Kano to replace PLACEHOLDER entries with field-verified GPS coordinates and current fuel-indexed fares.
- [ ] **Offline PWA / SQLite in WASM:** Cache database locally on the commuter's device for complete zero-connectivity operation.
- [ ] **Live Audio TTS:** Integration of open-weight Hausa/English Text-to-Speech (MeloTTS / Piper) for low-literacy travelers.

---

## 10. License

Released under the **MIT License**. Created for travelers, students, traders, and the people of Kano State, Nigeria.

