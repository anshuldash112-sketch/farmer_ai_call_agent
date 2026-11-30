"""
Farmer AI Call Agent - Full-Stack Web Application (Flask + Interactive Web UI)
Wraps the exact Knowledge Base, Multilingual Flows (English, Hindi, Odia),
Consent Verification, Intent Router, Human Helpline Handover, and Post-Call SMS Summary
from farmer_call_agent.py into a browser-accessible interactive phone simulator.
"""

from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# ==========================================
# 1. KNOWLEDGE BASE (From farmer_call_agent.py)
# ==========================================
KNOWLEDGE_BASE = {
    "schemes": [
        {
            "name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
            "benefit": "Rs. 6,000 per year in 3 equal installments of Rs. 2,000 directly to bank account.",
            "eligibility": "All landholding farmer families with cultivable land.",
            "documents": "Aadhaar Card, Land Ownership Papers (RoR/Khatauni), Bank Passbook.",
            "deadline": "e-KYC open year-round; next installment cutoff: 31st March.",
            "portal": "pmkisan.gov.in"
        },
        {
            "name": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
            "benefit": "Crop insurance against drought, flood, hailstorm, and pest attacks.",
            "eligibility": "All farmers growing notified crops (loanee & non-loanee).",
            "documents": "Aadhaar, Land Record, Sowing Certificate, Bank Account details.",
            "deadline": "Kharif: 31st July | Rabi: 31st December.",
            "portal": "pmfby.gov.in"
        },
        {
            "name": "KCC (Kisan Credit Card)",
            "benefit": "Short-term crop credit up to Rs. 3 Lakh at 4% effective interest (with timely repayment).",
            "eligibility": "Individual/joint cultivators, tenant farmers, oral lessees, and SHGs.",
            "documents": "ID Proof (Aadhaar/Voter ID), Address Proof, Land Documents, Passport Photo.",
            "deadline": "Apply anytime at nearest SBI, PNB, Union Bank, or Co-operative Bank.",
            "portal": "agriwelfare.gov.in"
        }
    ],
    "mandis_and_suppliers": {
        "bhubaneswar": {
            "mandis": [
                {"market": "Unit-1 Wholesale Mandi, Bhubaneswar", "crop": "Paddy (Common)", "price_per_quintal": "Rs. 2,300"},
                {"market": "Jatni Regulated Market", "crop": "Brinjal / Vegetables", "price_per_quintal": "Rs. 1,850"},
                {"market": "Cuttack Malgodown Mandi", "crop": "Green Gram (Moong)", "price_per_quintal": "Rs. 8,550"}
            ],
            "suppliers": [
                {"name": "Odisha State Seeds Corporation (OSSC) Outlet", "items": "Certified Paddy & Pulses Seeds", "contact": "0674-2550123"},
                {"name": "IFFCO Kisan Seva Kendra - Khordha", "items": "Urea, DAP, Bio-fertilizers at Govt MRP", "contact": "1800-103-1967"}
            ]
        },
        "default": {
            "mandis": [
                {"market": "District APMC Main Mandi", "crop": "Paddy", "price_per_quintal": "Rs. 2,300"},
                {"market": "Block Krishi Bazaar", "crop": "Wheat / Maize", "price_per_quintal": "Rs. 2,275"}
            ],
            "suppliers": [
                {"name": "District Co-operative Agri Input Store", "items": "Certified Seeds & NPK Fertilizers", "contact": "1800-180-1551"}
            ]
        }
    },
    "loans": [
        {"bank": "State Bank of India (SBI)", "scheme": "KCC Crop Loan", "interest_rate": "7% p.a. (4% after 3% prompt repayment subsidy)", "max_limit": "Rs. 3,00,000"},
        {"bank": "Odisha Gramya Bank / Regional Rural Bank", "scheme": "Krishi Tatkal Loan", "interest_rate": "4% effective p.a.", "max_limit": "Rs. 2,00,000"},
        {"bank": "NABARD / Co-operative Society", "scheme": "KCC Allied Activities (Dairy/Fishery)", "interest_rate": "4% effective p.a.", "max_limit": "Rs. 2,00,000"}
    ],
    "soil_and_climate": {
        "bhubaneswar": {
            "soil_type": "Red and Lateritic Sandy Loam (Slightly acidic, pH 5.8 - 6.5)",
            "soil_advice": "Apply 2 tonnes/hectare FYM (organic compost) and balanced NPK; low nitrogen detected.",
            "imd_weather": "IMD Outlook: Partly cloudy, temp 24°C - 31°C, light scattered rain expected in 48 hours.",
            "best_crops": "Rabi Paddy, Green Gram (Moong), Black Gram (Biri), Groundnut, and Winter Vegetables."
        },
        "default": {
            "soil_type": "Alluvial / Clay Loam (Balanced pH 6.8)",
            "soil_advice": "Get free Soil Health Card test at block office; add Zinc Sulphate if deficient.",
            "imd_weather": "IMD Outlook: Clear skies, moderate humidity (62%), dry spell for next 4 days.",
            "best_crops": "Wheat, Mustard, Chickpea (Chana), and Seasonal Vegetables."
        }
    }
}

GREETINGS = {
    "1": {
        "lang": "English",
        "speech_code": "en-IN",
        "welcome": "Namaste! Welcome to Kisan Sahayak AI Toll-Free Helpline (1800-XXX-FARM).",
        "consent": "Do you consent to us using your location and query to give personalized farming advice?",
        "ask_loc": "Please tell your district or city (e.g., Bhubaneswar).",
        "menu": [
            {"id": "1", "label": "Government Schemes (PM-KISAN, PMFBY, KCC)"},
            {"id": "2", "label": "Nearby Mandi Prices & Trusted Seed Suppliers"},
            {"id": "3", "label": "Low-Interest Loans & KCC Bank Comparison"},
            {"id": "4", "label": "Soil Health, IMD Weather & Best Crops"},
            {"id": "5", "label": "Talk to Human Helpline Officer"},
            {"id": "0", "label": "End Call & Get SMS Summary"}
        ]
    },
    "2": {
        "lang": "Hindi (हिंदी)",
        "speech_code": "hi-IN",
        "welcome": "नमस्ते! किसान सहायक AI टोल-फ्री हेल्पलाइन में आपका स्वागत है।",
        "consent": "क्या आप व्यक्तिगत कृषि सलाह के लिए अपनी लोकेशन साझा करने की सहमति देते हैं?",
        "ask_loc": "कृपया अपना जिला या शहर बताएं (जैसे Bhubaneswar)।",
        "menu": [
            {"id": "1", "label": "सरकारी योजनाएं (PM-KISAN, PMFBY, KCC)"},
            {"id": "2", "label": "नजदीकी मंडी भाव और प्रमाणित बीज विक्रेता"},
            {"id": "3", "label": "कम ब्याज वाले कृषि ऋण और KCC बैंक तुलना"},
            {"id": "4", "label": "मिट्टी की जांच, IMD मौसम और उपयुक्त फसलें"},
            {"id": "5", "label": "मानव हेल्पलाइन अधिकारी से बात करें"},
            {"id": "0", "label": "कॉल समाप्त करें और SMS सारांश प्राप्त करें"}
        ]
    },
    "3": {
        "lang": "Odia (ଓଡ଼ିଆ)",
        "speech_code": "or-IN",
        "welcome": "ନମସ୍କାର! କିଷାନ ସହାୟକ AI ଟୋଲ୍-ଫ୍ରି ହେଲ୍ପଲାଇନକୁ ସ୍ୱାଗତ।",
        "consent": "ବ୍ୟକ୍ତିଗତ କୃଷି ପରାମର୍ଶ ପାଇଁ ଆପଣଙ୍କ ସ୍ଥାନ ବ୍ୟବହାର କରିବାକୁ ସମ୍ମତି ଦେଉଛନ୍ତି କି?",
        "ask_loc": "ଦୟାକରି ଆପଣଙ୍କ ଜିଲ୍ଲା କିମ୍ବା ସହରର ନାମ କୁହନ୍ତୁ (ଯଥା: Bhubaneswar)।",
        "menu": [
            {"id": "1", "label": "ସରକାରୀ ଯୋଜନା (PM-KISAN, PMFBY, KCC)"},
            {"id": "2", "label": "ନିକଟସ୍ଥ ମଣ୍ଡି ଦର ଏବଂ ବିହନ ଯୋଗାଣକାରୀ"},
            {"id": "3", "label": "କମ୍ ସୁଧରେ କୃଷି ଋଣ ଏବଂ KCC ତୁଳନା"},
            {"id": "4", "label": "ମୃତ୍ତିକା ସ୍ୱାସ୍ଥ୍ୟ, IMD ପାଣିପାଗ ଏବଂ ଉପଯୁକ୍ତ ଫସଲ"},
            {"id": "5", "label": "ହେଲ୍ପଲାଇନ ଅଧିକାରୀଙ୍କ ସହ କଥା ହୁଅନ୍ତୁ"},
            {"id": "0", "label": "କଲ୍ ଶେଷ କରନ୍ତୁ ଏବଂ SMS ପାଆନ୍ତୁ"}
        ]
    }
}


# ==========================================
# 2. AGENTIC INTENT ROUTER & RAG RETRIEVER
# ==========================================
def detect_intent(query: str) -> str:
    q = query.lower().strip()
    if q in ["0", "exit", "quit", "bye", "end", "stop"]:
        return "END_CALL"
    if q in ["5", "human", "officer", "agent", "help", "unsure"]:
        return "HUMAN_HANDOVER"
    if q == "1" or any(w in q for w in ["scheme", "yojana", "kisan", "pmfby", "insurance", "subsidy", "bima", "योजना", "ଯୋଜନା"]):
        return "GOVT_SCHEMES"
    if q == "2" or any(w in q for w in ["mandi", "price", "sell", "market", "seed", "fertilizer", "supplier", "buyer", "मंडी", "ମଣ୍ଡି"]):
        return "SUPPLIERS_BUYERS"
    if q == "3" or any(w in q for w in ["loan", "kcc", "credit", "bank", "interest", "money", "borrow", "ऋण", "ଋଣ"]):
        return "LOAN_FINDER"
    if q == "4" or any(w in q for w in ["soil", "weather", "rain", "crop", "climate", "imd", "mitti", "मिट्टी", "ପାଣିପାଗ"]):
        return "SOIL_CLIMATE"
    return "UNKNOWN"


def generate_agent_response(intent: str, location: str):
    loc_key = location.lower().strip()
    if loc_key not in KNOWLEDGE_BASE["mandis_and_suppliers"]:
        loc_key = "default"

    if intent == "GOVT_SCHEMES":
        lines = ["Here are the top verified Government Schemes for you:"]
        for s in KNOWLEDGE_BASE["schemes"]:
            lines.append(
                f"• {s['name']}: {s['benefit']} | Eligibility: {s['eligibility']} | "
                f"Docs: {s['documents']} | Portal: {s['portal']}"
            )
        return "\n".join(lines), "Schemes checked: PM-KISAN, PMFBY, KCC (pmkisan.gov.in)."

    elif intent == "SUPPLIERS_BUYERS":
        data = KNOWLEDGE_BASE["mandis_and_suppliers"][loc_key]
        lines = [f"Nearby Mandi Prices & Trusted Suppliers for {location.title()}:"]
        for m in data["mandis"]:
            lines.append(f"• Mandi: {m['market']} -> {m['crop']} @ {m['price_per_quintal']}")
        for sup in data["suppliers"]:
            lines.append(f"• Trusted Supplier: {sup['name']} ({sup['items']}) - Call: {sup['contact']}")
        return "\n".join(lines), f"Mandi rates & seed suppliers shared for {location.title()}."

    elif intent == "LOAN_FINDER":
        lines = ["Low-Interest Agricultural Loan & KCC Options:"]
        for loan in KNOWLEDGE_BASE["loans"]:
            lines.append(
                f"• {loan['bank']} ({loan['scheme']}): Interest {loan['interest_rate']} | Max Limit: {loan['max_limit']}"
            )
        lines.append("Tip: Repaying KCC within 1 year gives 3% extra interest subvention (effective 4% rate).")
        return "\n".join(lines), "KCC & Bank Loan rates compared (4% effective interest)."

    elif intent == "SOIL_CLIMATE":
        sc = KNOWLEDGE_BASE["soil_and_climate"].get(loc_key, KNOWLEDGE_BASE["soil_and_climate"]["default"])
        reply = (
            f"Soil & IMD Climate Advisory for {location.title()}:\n"
            f"• Soil Profile: {sc['soil_type']}\n"
            f"• Soil Health Tip: {sc['soil_advice']}\n"
            f"• Weather Forecast: {sc['imd_weather']}\n"
            f"• Recommended Crops: {sc['best_crops']}"
        )
        return reply, f"Soil & IMD Weather advisory sent for {location.title()}."

    return None, None


def build_sms_summary(phone_number: str, location: str, lang_name: str, summary_notes: list) -> str:
    timestamp = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    sms_text = (
        f"--- KISAN SAHAYAK AI SMS SUMMARY ---\n"
        f"To: {phone_number} | Location: {location.title()} | Lang: {lang_name}\n"
        f"Time: {timestamp}\n"
        + ("\n".join(f"- {note}" for note in summary_notes) if summary_notes else "- General Helpline Inquiry")
        + "\nOfficial Portals: pmkisan.gov.in | soilhealth.dac.gov.in | KCC Helpline: 1800-180-1551"
    )
    with open("call_sms_logs.txt", "a", encoding="utf-8") as f:
        f.write(sms_text + "\n\n")
    return sms_text


# ==========================================
# 3. FLASK ROUTES & REST API ENDPOINTS
# ==========================================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start-call", methods=["POST"])
def start_call():
    data = request.get_json(force=True)
    lang_choice = str(data.get("lang", "1"))
    if lang_choice not in GREETINGS:
        lang_choice = "1"
    pack = GREETINGS[lang_choice]
    return jsonify({
        "status": "consent_required",
        "lang": pack["lang"],
        "speech_code": pack["speech_code"],
        "welcome": pack["welcome"],
        "consent_prompt": pack["consent"]
    })


@app.route("/api/consent", methods=["POST"])
def verify_consent():
    data = request.get_json(force=True)
    lang_choice = str(data.get("lang", "1"))
    pack = GREETINGS.get(lang_choice, GREETINGS["1"])
    consent = bool(data.get("consent", False))
    location = (data.get("location") or "Bhubaneswar").strip()

    if not consent:
        return jsonify({
            "status": "ended",
            "reply": "Thank you for calling Kisan Sahayak. Connecting you to Kisan Call Centre (1800-180-1551) without storing data."
        })

    return jsonify({
        "status": "active",
        "location": location.title(),
        "reply": f"{pack['ask_loc']} Location set to {location.title()}. How can I help you today?",
        "menu": pack["menu"]
    })


@app.route("/api/query", methods=["POST"])
def process_query():
    data = request.get_json(force=True)
    lang_choice = str(data.get("lang", "1"))
    pack = GREETINGS.get(lang_choice, GREETINGS["1"])
    user_query = str(data.get("query", "")).strip()
    location = (data.get("location") or "Bhubaneswar").strip()
    phone_number = (data.get("phone") or "+91-9876543210").strip()
    sms_notes = list(data.get("sms_notes") or [])

    intent = detect_intent(user_query)

    if intent == "END_CALL":
        sms_text = build_sms_summary(phone_number, location, pack["lang"], sms_notes)
        return jsonify({
            "status": "ended",
            "intent": intent,
            "reply": "Thank you for calling Kisan Sahayak AI! Sending your call summary via SMS now.",
            "sms_summary": sms_text,
            "sms_notes": sms_notes
        })

    if intent == "HUMAN_HANDOVER":
        note = "Escalated to Human Helpline Officer (1800-180-1551)."
        if note not in sms_notes:
            sms_notes.append(note)
        sms_text = build_sms_summary(phone_number, location, pack["lang"], sms_notes)
        return jsonify({
            "status": "ended",
            "intent": intent,
            "reply": "Transferring your call to a live Agriculture Officer at Kisan Call Centre (1800-180-1551). Please hold...",
            "sms_summary": sms_text,
            "sms_notes": sms_notes
        })

    if intent == "UNKNOWN":
        return jsonify({
            "status": "active",
            "intent": intent,
            "reply": "I want to make sure you get accurate official advice. Let me connect you to a human helpline specialist (1800-180-1551), or you can pick options 1 to 4.",
            "sms_notes": sms_notes
        })

    response_text, sms_note = generate_agent_response(intent, location)
    if sms_note and sms_note not in sms_notes:
        sms_notes.append(sms_note)

    return jsonify({
        "status": "active",
        "intent": intent,
        "reply": response_text,
        "sms_notes": sms_notes
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
