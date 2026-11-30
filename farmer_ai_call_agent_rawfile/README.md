# Farmer AI Call Agent — Full-Stack Web Application

Converts `farmer_call_agent.py` into an interactive Flask web application with:
- Multilingual support: English, Hindi (हिंदी), and Odia (ଓଡ଼ିଆ)
- Privacy & location consent verification
- All 4 core modules (Govt. Schemes, Mandi Prices & Suppliers, Low-Interest Loans, Soil & IMD Climate)
- Human helpline handover & post-call SMS summary generator (`call_sms_logs.txt`)
- Browser Text-to-Speech (TTS) & Web Speech API voice input

## Run Instructions
```bash
pip install -r requirements.txt
python3 app.py
```
Open `http://127.0.0.1:5000` in your browser.
