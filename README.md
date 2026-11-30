# farmer_ai_call_agent
100% Python prototype of an AI call agent for farmers with English, Hindi, and Odia support, consent checks, and helpline flows for schemes, mandi prices, loans, and soil/weather advice—requiring no app, smartphone, or internet on the farmer's side.
Farmer AI Call Agent (100% Python Prototype)

An accessible, voice-first AI toll-free helpline prototype designed to bridge the digital divide for rural farmers. Built entirely in Python, the system operates over standard voice calls—requiring no smartphone, mobile app, or internet connection on the farmer's end.

Key Features
Multilingual Support: Seamless call interaction in English, Hindi (हिन्दी), and Odia (ଓଡ଼ିଆ).

Privacy & Consent First: Built-in user verification and explicit consent checks before accessing location data for personalized recommendations.

Four Core Agricultural Modules:

Government Schemes: Eligibility and application guidance for PM-KISAN, PMFBY, and KCC.

Mandi Prices & Verified Suppliers: Real-time market crop rates and connections to trusted local buyers and input suppliers.

Low-Interest Agricultural Loans: Comparison of rural bank credit schemes and Kisan Credit Card interest rates.

Soil Health & Climate Advisor: District-specific weather forecasts, soil nutrition tips, and optimal crop planning.

Human Escalation & SMS Summary: Instant transfer to a live agricultural helpline officer when needed, followed by an automated post-call SMS summary.

Prototype Modes
Mode 1 (Text / Keypad Call Simulator): Interactive terminal-based IVR and conversational simulator for reliable testing and demonstrations without audio hardware dependencies.

Mode 2 (Live Mic & Speaker Voice Mode): Real-time speech-to-text and text-to-speech call simulation, paired with a Twilio webhook server (twilio_phone_server.py) for live telephony integration.
