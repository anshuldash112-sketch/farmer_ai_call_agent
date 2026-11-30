"""
Optional Real Phone Call Webhook Server (100% Python using Flask + Twilio)
Use this file if you want to connect a real phone number via Twilio during your hackathon pitch!
Run:
    pip install flask twilio
    python twilio_phone_server.py
"""

from flask import Flask, request
from twilio.twiml.voice_response import VoiceResponse, Gather
from farmer_call_agent import generate_agent_response, detect_intent

app = Flask(__name__)


@app.route("/incoming-call", methods=["POST"])
def incoming_call():
    """Handles an incoming phone call from any basic feature phone."""
    response = VoiceResponse()
    gather = Gather(num_digits=1, action="/handle-menu", method="POST", timeout=6)
    gather.say(
        "Namaste! Welcome to Kisan Sahayak AI. "
        "Press 1 for Government Schemes. "
        "Press 2 for Mandi Prices and Seed Suppliers. "
        "Press 3 for Low Interest Loans and K C C. "
        "Press 4 for Soil Health and Weather Advisory. "
        "Press 5 to speak with a human officer.",
        voice="Polly.Aditi",
        language="en-IN"
    )
    response.append(gather)
    response.say("We did not receive any input. Goodbye!")
    return str(response)


@app.route("/handle-menu", methods=["POST"])
def handle_menu():
    """Processes the farmer's keypad press and speaks the verified answer."""
    digit = request.values.get("Digits", "")
    response = VoiceResponse()

    intent = detect_intent(digit)
    if intent in ["GOVT_SCHEMES", "SUPPLIERS_BUYERS", "LOAN_FINDER", "SOIL_CLIMATE"]:
        answer, _ = generate_agent_response(intent, location="Bhubaneswar")
        # Clean bullet symbols for smooth voice reading
        clean_speech = answer.replace("•", ".").replace("\n", " ")
        response.say(clean_speech, voice="Polly.Aditi", language="en-IN")
        response.say("An S M S summary has been sent to your mobile number. Thank you for calling!", voice="Polly.Aditi")
    else:
        response.say("Connecting you to the Kisan Call Centre human helpline. Please stay on the line.", voice="Polly.Aditi")

    return str(response)


if __name__ == "__main__":
    print("Starting Twilio Voice Webhook Server on http://127.0.0.1:5000/incoming-call")
    app.run(port=5000, debug=True)
