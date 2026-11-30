let ttsEnabled = true;
let speechCode = "en-IN";
let smsNotes = [];

function toggleTTS() {
  ttsEnabled = !ttsEnabled;
  const btn = document.getElementById("ttsToggle");
  btn.textContent = ttsEnabled ? "🔊 AI Voice Audio: ON" : "🔇 AI Voice Audio: OFF";
  if (!ttsEnabled && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}

function speakText(text) {
  if (!ttsEnabled || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const clean = text.replace(/[•|]/g, " ");
  const utter = new SpeechSynthesisUtterance(clean);
  utter.lang = speechCode;
  utter.rate = 1.0;
  window.speechSynthesis.speak(utter);
}

function appendMessage(type, label, text) {
  const stream = document.getElementById("chatStream");
  const card = document.createElement("div");
  card.className = `msg ${type}`;
  card.innerHTML = `<span class="msg-meta">${label}</span><p>${text}</p>`;
  stream.appendChild(card);
  stream.scrollTop = stream.scrollHeight;
  if (type === "agent") {
    speakText(text);
  }
}

function switchStep(stepId) {
  ["stepDial", "stepConsent", "stepActive", "stepEnded"].forEach(id => {
    document.getElementById(id).classList.add("hidden");
  });
  document.getElementById(stepId).classList.remove("hidden");
}

function setStatus(mode, text) {
  const badge = document.getElementById("callStatus");
  badge.className = `status-badge ${mode}`;
  badge.textContent = text;
}

async function startCall() {
  smsNotes = [];
  document.getElementById("smsDrawer").classList.add("hidden");
  const phone = document.getElementById("phoneInput").value.trim() || "+91-9876543210";
  const lang = document.getElementById("langSelect").value;

  const res = await fetch("/api/start-call", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phone, lang })
  });
  const data = await res.json();
  speechCode = data.speech_code;

  setStatus("live", "CALL CONNECTED");
  appendMessage("system", "INCOMING TOLL-FREE CALL", `Connected ${phone} → 1800-180-FARM (${data.lang})`);
  appendMessage("agent", "AI VOICE AGENT", `${data.welcome}\n${data.consent_prompt}`);
  switchStep("stepConsent");
}

async function submitConsent(consent) {
  const lang = document.getElementById("langSelect").value;
  const location = document.getElementById("locationInput").value.trim() || "Bhubaneswar";

  appendMessage("farmer", "FARMER RESPONSE", consent ? `Yes (District: ${location})` : "No, Decline");

  const res = await fetch("/api/consent", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lang, consent, location })
  });
  const data = await res.json();

  if (data.status === "ended") {
    appendMessage("agent", "AI VOICE AGENT", data.reply);
    setStatus("ended", "CALL ENDED");
    switchStep("stepEnded");
    return;
  }

  document.getElementById("activeLoc").textContent = data.location;
  document.getElementById("activeLang").textContent = document.getElementById("langSelect").selectedOptions[0].text;
  appendMessage("agent", "AI VOICE AGENT", data.reply);

  const keypad = document.getElementById("ivrKeypad");
  keypad.innerHTML = "";
  data.menu.forEach(item => {
    const btn = document.createElement("button");
    btn.className = "keypad-btn" + (item.id === "0" ? " hangup" : "");
    btn.innerHTML = `<strong>[${item.id}]</strong> ${item.label}`;
    btn.onclick = () => sendQuery(item.id, `[Keypad ${item.id}] ${item.label}`);
    keypad.appendChild(btn);
  });

  switchStep("stepActive");
}

async function sendQuery(rawQuery, displayLabel) {
  const lang = document.getElementById("langSelect").value;
  const location = document.getElementById("locationInput").value.trim() || "Bhubaneswar";
  const phone = document.getElementById("phoneInput").value.trim() || "+91-9876543210";

  appendMessage("farmer", "FARMER", displayLabel || rawQuery);

  const res = await fetch("/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      lang,
      query: rawQuery,
      location,
      phone,
      sms_notes: smsNotes
    })
  });
  const data = await res.json();
  smsNotes = data.sms_notes || smsNotes;

  appendMessage("agent", "AI VOICE AGENT", data.reply);

  if (data.status === "ended") {
    setStatus("ended", "CALL ENDED");
    if (data.sms_summary) {
      document.getElementById("smsContent").textContent = data.sms_summary;
      document.getElementById("smsDrawer").classList.remove("hidden");
    }
    switchStep("stepEnded");
  }
}

function sendFreeQuery() {
  const input = document.getElementById("queryInput");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  sendQuery(text, text);
}

function startVoiceRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert("Browser speech recognition is not supported here. Please type your query or click a keypad button.");
    return;
  }
  const recognition = new SpeechRecognition();
  recognition.lang = speechCode;
  recognition.onresult = (event) => {
    const spoken = event.results[0][0].transcript;
    sendQuery(spoken, `🎤 "${spoken}"`);
  };
  recognition.start();
}

function clearLogs() {
  document.getElementById("chatStream").innerHTML = "";
}

function resetDemo() {
  setStatus("ready", "READY TO DIAL");
  switchStep("stepDial");
}
