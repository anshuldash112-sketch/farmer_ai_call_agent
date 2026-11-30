# 🌾 Farmer AI Call Agent (100% Python Hackathon Prototype)

A beginner-friendly, **100% Python** prototype of the **AI Call Agent for Farmers** presented in `Farmer_AI_Call_Agent_TechXpress.pptx`.

Farmers can call using **any basic phone** (no smartphone, app, or internet needed) and get verified guidance in their local language across 4 pillars:
1. **Govt. Schemes Guide** (`PM-KISAN`, `PMFBY`, `KCC`)
2. **Suppliers & Buyers** (Nearby mandi prices & trusted seed/fertilizer stores)
3. **Low-Interest Loan Finder** (KCC & bank interest rate comparisons)
4. **Soil & Climate Advisor** (Soil health profile, IMD rainfall forecast & recommended crops)

---

## 📁 Project Files
- `farmer_call_agent.py` — Complete standalone Python prototype (zero external libraries required to run in simulator mode; optional mic/speaker voice support).
- `twilio_phone_server.py` — Optional Python webhook server (`Flask` + `Twilio`) to connect a real toll-free phone number.
- `requirements.txt` — Optional packages for live microphone Speech-to-Text, Text-to-Speech, and Twilio telephony.

---

## 🚀 How to Run (Takes 10 Seconds)

### Option 1: Zero-Dependency Run (Works Instantly on Any Machine)
No installation needed—uses Python's standard library:
```bash
python3 farmer_call_agent.py
```
Select **Mode 1 (Text/Keypad Call Simulator)** to test natural questions (e.g., *"Tell me about PM-KISAN"*, *"Mandi prices"*, *"KCC loan"*, *"Soil and weather"*) or press `1–5` just like a phone keypad. After ending the call (`0`), it generates a **Post-Call SMS Summary** and saves it to `call_sms_logs.txt`.

### Option 2: Enable Live Microphone & Speaker Voice
```bash
pip install SpeechRecognition pyttsx3 pyaudio
python3 farmer_call_agent.py
```
Select **Mode 2** to speak into your mic and hear the AI reply out loud.

### Option 3: Connect a Real Phone Call (Twilio + Python)
```bash
pip install flask twilio
python3 twilio_phone_server.py
```
Expose port `5000` (e.g., using `ngrok http 5000`) and paste the `/incoming-call` URL into your Twilio Voice Webhook.
