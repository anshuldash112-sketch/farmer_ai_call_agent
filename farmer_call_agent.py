"""
Farmer AI Call Agent - Beginner-Friendly Hackathon Prototype (100% Python)
Covers all 4 modules from the PPT:
  1. Govt. Schemes Guide (PM-KISAN, PMFBY, KCC)
  2. Suppliers & Buyers (Mandis, live prices, trusted seed suppliers)
  3. Low-Interest Loan Finder (KCC & subsidised bank loans)
  4. Soil & Climate Advisor (Soil health, IMD rainfall/weather, best crops)
Plus: Multilingual mode (English, Hindi, Odia), Consent check, Human Helpline Handover,
and Post-Call SMS Summary simulation.
"""

import json
import time
from datetime import datetime

# Optional voice support (works even if microphone/speakers are not installed)
try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False


# ==========================================
# 1. KNOWLEDGE BASE (Official Data Mockups)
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

# Multilingual Prompts (English, Hindi, Odia)
GREETINGS = {
    "1": {
        "lang": "English",
        "welcome": "Namaste! Welcome to Kisan Sahayak AI Toll-Free Helpline (1800-XXX-FARM).",
        "consent": "Do you consent to us using your location and query to give personalized farming advice? (yes/no): ",
        "ask_loc": "Please tell your district or city (e.g., Bhubaneswar): ",
        "menu": "\nHow can I help you today? Speak or type your question:\n"
                "  [1] Government Schemes (PM-KISAN, PMFBY, KCC)\n"
                "  [2] Nearby Mandi Prices & Trusted Seed Suppliers\n"
                "  [3] Low-Interest Loans & KCC Bank Comparison\n"
                "  [4] Soil Health, IMD Weather & Best Crops\n"
                "  [5] Talk to Human Helpline Officer\n"
                "  [0] End Call & Get SMS Summary\n"
    },
    "2": {
        "lang": "Hindi (हिंदी)",
        "welcome": "नमस्ते! किसान सहायक AI टोल-फ्री हेल्पलाइन में आपका स्वागत है।",
        "consent": "क्या आप व्यक्तिगत कृषि सलाह के लिए अपनी लोकेशन साझा करने की सहमति देते हैं? (yes/no): ",
        "ask_loc": "कृपया अपना जिला या शहर बताएं (जैसे Bhubaneswar): ",
        "menu": "\nमैं आपकी क्या मदद कर सकता हूँ? अपना प्रश्न बोलें या लिखें:\n"
                "  [1] सरकारी योजनाएं (PM-KISAN, PMFBY, KCC)\n"
                "  [2] नजदीकी मंडी भाव और प्रमाणित बीज विक्रेता\n"
                "  [3] कम ब्याज वाले कृषि ऋण और KCC बैंक तुलना\n"
                "  [4] मिट्टी की जांच, IMD मौसम और उपयुक्त फसलें\n"
                "  [5] मानव हेल्पलाइन अधिकारी से बात करें\n"
                "  [0] कॉल समाप्त करें और SMS सारांश प्राप्त करें\n"
    },
    "3": {
        "lang": "Odia (ଓଡ଼ିଆ)",
        "welcome": "ନମସ୍କାର! କିଷାନ ସହାୟକ AI ଟୋଲ୍-ଫ୍ରି ହେଲ୍ପଲାଇନକୁ ସ୍ୱାଗତ।",
        "consent": "ବ୍ୟକ୍ତିଗତ କୃଷି ପରାମର୍ଶ ପାଇଁ ଆପଣଙ୍କ ସ୍ଥାନ ବ୍ୟବହାର କରିବାକୁ ସମ୍ମତି ଦେଉଛନ୍ତି କି? (yes/no): ",
        "ask_loc": "ଦୟାକରି ଆପଣଙ୍କ ଜିଲ୍ଲା କିମ୍ବା ସହରର ନାମ କୁହନ୍ତୁ (ଯଥା: Bhubaneswar): ",
        "menu": "\nଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି? ଆପଣଙ୍କ ପ୍ରଶ୍ନ କୁହନ୍ତୁ କିମ୍ବା ଟାଇପ୍ କରନ୍ତୁ:\n"
                "  [1] ସରକାରୀ ଯୋଜନା (PM-KISAN, PMFBY, KCC)\n"
                "  [2] ନିକଟସ୍ଥ ମଣ୍ଡି ଦର ଏବଂ ବିହନ ଯୋଗାଣକାରୀ\n"
                "  [3] କମ୍ ସୁଧରେ କୃଷି ଋଣ ଏବଂ KCC ତୁଳନା\n"
                "  [4] ମାଟି ସ୍ୱାସ୍ଥ୍ୟ, IMD ପାଣିପାଗ ଏବଂ ଉପଯୁକ୍ତ ଫସଲ\n"
                "  [5] ହେଲ୍ପଲାଇନ ଅଧିକାରୀଙ୍କ ସହ କଥା ହୁଅନ୍ତୁ\n"
                "  [0] କଲ୍ ଶେଷ କରନ୍ତୁ ଏବଂ SMS ପାଆନ୍ତୁ\n"
    }
}


# ==========================================
# 2. VOICE ENGINE (STT + TTS with Safe Fallback)
# ==========================================
def speak(text, enable_voice=False):
    """Outputs agent response as text and optional Text-to-Speech audio."""
    print(f"\n[AI VOICE AGENT]: {text}")
    if enable_voice and TTS_AVAILABLE:
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass


def listen(prompt_text, enable_voice=False):
    """Captures farmer query via Microphone (STT) or Keyboard input."""
    if enable_voice and STT_AVAILABLE:
        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                print(f"\n🎤 Listening... ({prompt_text.strip()})")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5)
                text = recognizer.recognize_google(audio)
                print(f"[FARMER SAID]: {text}")
                return text
        except Exception:
            print("(Voice not detected, switching to keypad/text input...)")
    return input(prompt_text).strip()


# ==========================================
# 3. AGENTIC INTENT ROUTER & RAG RETRIEVER
# ==========================================
def detect_intent(query):
    """
    Matches natural farmer speech/text OR menu number to the 4 core modules.
    """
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


def generate_agent_response(intent, location):
    """Retrieves verified official records based on intent and farmer location."""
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


# ==========================================
# 4. POST-CALL SMS SUMMARY GENERATOR
# ==========================================
def send_sms_summary(phone_number, location, lang_name, summary_notes):
    """Simulates sending a crisp post-call SMS summary to the farmer's basic phone."""
    timestamp = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    sms_text = (
        f"--- KISAN SAHAYAK AI SMS SUMMARY ---\n"
        f"To: {phone_number} | Location: {location.title()} | Lang: {lang_name}\n"
        f"Time: {timestamp}\n"
        + ("\n".join(f"- {note}" for note in summary_notes) if summary_notes else "- General Helpline Inquiry")
        + "\nOfficial Portals: pmkisan.gov.in | soilhealth.dac.gov.in | KCC Helpline: 1800-180-1551"
    )
    print("\n" + "=" * 55)
    print("📩 POST-CALL SMS DELIVERED TO FARMER'S PHONE:")
    print(sms_text)
    print("=" * 55)

    # Save log to file for hackathon demo proof
    with open("call_sms_logs.txt", "a", encoding="utf-8") as f:
        f.write(sms_text + "\n\n")


# ==========================================
# 5. MAIN CALL FLOW
# ==========================================
def run_farmer_call_agent():
    print("=" * 60)
    print("   🌾 FARMER AI CALL AGENT (100% PYTHON PROTOTYPE) 🌾")
    print("   No App, Smartphone, or Internet Needed for the Farmer")
    print("=" * 60)

    mode = input("Select Demo Mode -> [1] Text/Keypad Call Simulator  [2] Live Mic + Speaker Voice Mode: ").strip()
    enable_voice = (mode == "2")
    if enable_voice and (not STT_AVAILABLE or not TTS_AVAILABLE):
        print("Note: 'SpeechRecognition' or 'pyttsx3' not installed. Running in Text Simulator mode.")
        enable_voice = False

    phone_number = input("Enter Farmer's Mobile Number (e.g., +91-9876543210): ").strip() or "+91-9876543210"
    print("\n📞 Incoming Call Connected to Toll-Free Number: 1800-180-FARM...")
    time.sleep(0.5)

    print("\nSelect Language / भाषा चुनें / ଭାଷା ବାଛନ୍ତୁ:")
    print("  [1] English   [2] Hindi (हिंदी)   [3] Odia (ଓଡ଼ିଆ)")
    lang_choice = input("Enter 1, 2, or 3: ").strip()
    if lang_choice not in GREETINGS:
        lang_choice = "1"

    lang_pack = GREETINGS[lang_choice]
    speak(lang_pack["welcome"], enable_voice)

    # Data Consent Check (from Slide 6: Data & Security)
    consent = input(lang_pack["consent"]).strip().lower()
    if consent not in ["yes", "y", "ha", "haan", "1"]:
        speak("Thank you for calling Kisan Sahayak. Connecting you to Kisan Call Centre (1800-180-1551) without storing data.", enable_voice)
        return

    location = input(lang_pack["ask_loc"]).strip() or "Bhubaneswar"
    sms_notes = []

    while True:
        print(lang_pack["menu"])
        user_query = listen("Your choice or question: ", enable_voice)
        intent = detect_intent(user_query)

        if intent == "END_CALL":
            speak("Thank you for calling Kisan Sahayak AI! Sending your call summary via SMS now.", enable_voice)
            send_sms_summary(phone_number, location, lang_pack["lang"], sms_notes)
            break

        elif intent == "HUMAN_HANDOVER":
            speak("Transferring your call to a live Agriculture Officer at Kisan Call Centre (1800-180-1551). Please hold...", enable_voice)
            sms_notes.append("Escalated to Human Helpline Officer (1800-180-1551).")
            send_sms_summary(phone_number, location, lang_pack["lang"], sms_notes)
            break

        elif intent == "UNKNOWN":
            speak("I want to make sure you get accurate official advice. Let me connect you to a human helpline specialist (1800-180-1551), or you can pick options 1 to 4.", enable_voice)

        else:
            response_text, sms_note = generate_agent_response(intent, location)
            speak(response_text, enable_voice)
            if sms_note and sms_note not in sms_notes:
                sms_notes.append(sms_note)


if __name__ == "__main__":
    run_farmer_call_agent()
