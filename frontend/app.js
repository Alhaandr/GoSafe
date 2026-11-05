// GoSafe&Lux Frontend Application Logic

let currentMode = "city"; // "city" or "travel"
let currentTier = "all";  // "all", "Safe", "Lux"
let speechRecognition = null;
let isRecording = false;

document.addEventListener("DOMContentLoaded", () => {
  initUIElements();
  initSpeech();
  initServiceWorker();
});

function initServiceWorker() {
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/service-worker.js').catch(err => {
      console.log('SW registration optional:', err);
    });
  }
}

function speakText(text, lang = "en") {
  if (!('speechSynthesis' in window)) {
    alert("Speech synthesis is not supported on this device.");
    return;
  }

  // Cancel any active speech
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.cancel();
    return;
  }

  // Clean markdown / asterisks from speech text
  const cleanSpeech = text
    .replace(/[#\*_`]/g, '')
    .replace(/₦/g, ' Naira ')
    .replace(/NGN/g, ' Naira ');

  const utterance = new SpeechSynthesisUtterance(cleanSpeech);
  utterance.lang = lang === "hausa" ? "ha-NG" : "en-NG";
  utterance.rate = 0.95; // slightly slower for maximum clarity
  window.speechSynthesis.speak(utterance);
}

function initUIElements() {
  const chatArea = document.getElementById("chatArea");
  const messageInput = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const voiceBtn = document.getElementById("voiceBtn");
  const cancelRecordBtn = document.getElementById("cancelRecordBtn");

  // Mode buttons
  const modeCityBtn = document.getElementById("modeCityBtn");
  const modeTravelBtn = document.getElementById("modeTravelBtn");
  const tierSelector = document.getElementById("tierSelector");
  const tierAllBtn = document.getElementById("tierAllBtn");
  const tierSafeBtn = document.getElementById("tierSafeBtn");
  const tierLuxBtn = document.getElementById("tierLuxBtn");

  // Modals
  const correctionModal = document.getElementById("correctionModal");
  const correctionModalBtn = document.getElementById("correctionModalBtn");
  const closeCorrectionModal = document.getElementById("closeCorrectionModal");
  const cancelCorrBtn = document.getElementById("cancelCorrBtn");
  const correctionForm = document.getElementById("correctionForm");

  const emergencyModal = document.getElementById("emergencyModal");
  const emergencyBtn = document.getElementById("emergencyBtn");
  const closeEmergencyModal = document.getElementById("closeEmergencyModal");
  const closeEmergencyBtn = document.getElementById("closeEmergencyBtn");

  // Mode switching
  modeCityBtn.addEventListener("click", () => {
    currentMode = "city";
    modeCityBtn.classList.add("active");
    modeTravelBtn.classList.remove("active");
    tierSelector.classList.add("hidden");
    messageInput.placeholder = "Tambayi hanyar cikin gari, kudin Keke ko tsaro...";
  });

  modeTravelBtn.addEventListener("click", () => {
    currentMode = "travel";
    modeTravelBtn.classList.add("active");
    modeCityBtn.classList.remove("active");
    tierSelector.classList.remove("hidden");
    messageInput.placeholder = "Ask travel routes to Abuja, Kaduna, Lagos, Jos (Safe vs Lux)...";
  });

  // Tier switching
  const tierButtons = [tierAllBtn, tierSafeBtn, tierLuxBtn];
  tierButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      tierButtons.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      if (btn === tierSafeBtn) currentTier = "Safe";
      else if (btn === tierLuxBtn) currentTier = "Lux";
      else currentTier = "all";
    });
  });

  // Quick Chips
  document.querySelectorAll(".chip").forEach(chip => {
    chip.addEventListener("click", () => {
      const q = chip.getAttribute("data-query");
      messageInput.value = q;
      sendMessage();
    });
  });

  // Auto-resize textarea
  messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";
    messageInput.style.height = Math.min(messageInput.scrollHeight, 100) + "px";
  });

  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener("click", sendMessage);

  // Correction Modal handlers
  correctionModalBtn.addEventListener("click", () => {
    document.getElementById("corrRouteType").value = currentMode;
    correctionModal.classList.remove("hidden");
  });

  const closeCorr = () => correctionModal.classList.add("hidden");
  closeCorrectionModal.addEventListener("click", closeCorr);
  cancelCorrBtn.addEventListener("click", closeCorr);

  correctionForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      route_type: document.getElementById("corrRouteType").value,
      origin_name: document.getElementById("corrOrigin").value,
      destination_name: document.getElementById("corrDestination").value,
      suggested_min_fare: parseInt(document.getElementById("corrMinFare").value) || null,
      suggested_max_fare: parseInt(document.getElementById("corrMaxFare").value) || null,
      notes: document.getElementById("corrNotes").value,
      submitted_by: document.getElementById("corrSubmittedBy").value || "Anonymous Traveler"
    };

    try {
      const res = await fetch("/api/corrections", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      alert("✅ Na gode! Your fare update has been submitted for verification.");
      correctionForm.reset();
      closeCorr();
    } catch (err) {
      alert("Error submitting correction. Please try again.");
    }
  });

  // Emergency Modal handlers
  emergencyBtn.addEventListener("click", async () => {
    emergencyModal.classList.remove("hidden");
    const container = document.getElementById("emergencyList");
    container.innerHTML = "<p>Loading verified Kano emergency lines...</p>";

    try {
      const res = await fetch("/api/emergency");
      const data = await res.json();
      container.innerHTML = "";
      data.contacts.forEach(c => {
        const item = document.createElement("div");
        item.className = "emergency-item";
        item.innerHTML = `
          <h4>${c.organization} (${c.unit_name})</h4>
          <p>Jurisdiction: ${c.jurisdiction}</p>
          <p>Coverage: ${c.coverage_area}</p>
          <a href="tel:${c.phone_numbers.split(',')[0].trim()}">📞 Call: ${c.phone_numbers}</a>
        `;
        container.appendChild(item);
      });
    } catch (err) {
      container.innerHTML = "<p>Could not fetch emergency numbers. Check network connection.</p>";
    }
  });

  const closeEmerg = () => emergencyModal.classList.add("hidden");
  closeEmergencyModal.addEventListener("click", closeEmerg);
  closeEmergencyBtn.addEventListener("click", closeEmerg);
}

function initSpeech() {
  const voiceBtn = document.getElementById("voiceBtn");
  const recordingStatus = document.getElementById("recordingStatus");
  const cancelRecordBtn = document.getElementById("cancelRecordBtn");
  const messageInput = document.getElementById("messageInput");

  // Check Web Speech API support
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (SpeechRecognition) {
    speechRecognition = new SpeechRecognition();
    speechRecognition.continuous = false;
    speechRecognition.interimResults = false;
    // Set language to Hausa (Nigeria) if possible, with English fallback
    speechRecognition.lang = currentMode === "city" ? "ha-NG" : "en-NG";

    speechRecognition.onstart = () => {
      isRecording = true;
      voiceBtn.classList.add("recording");
      recordingStatus.classList.remove("hidden");
    };

    speechRecognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      messageInput.value = transcript;
      stopRecording();
      // Optional: automatically send after speech
      setTimeout(() => sendMessage(), 400);
    };

    speechRecognition.onerror = (e) => {
      console.warn("Speech recognition error:", e);
      stopRecording();
    };

    speechRecognition.onend = () => {
      stopRecording();
    };

    voiceBtn.addEventListener("click", () => {
      if (isRecording) {
        speechRecognition.stop();
      } else {
        speechRecognition.lang = currentMode === "city" ? "ha-NG" : "en-NG";
        speechRecognition.start();
      }
    });

    cancelRecordBtn.addEventListener("click", () => {
      if (speechRecognition) speechRecognition.abort();
      stopRecording();
    });
  } else {
    // If browser doesn't have Web Speech API
    voiceBtn.addEventListener("click", () => {
      alert("Microphone voice input is best supported in modern mobile Chrome/Safari. You can type directly in the box.");
    });
  }
}

function stopRecording() {
  isRecording = false;
  const voiceBtn = document.getElementById("voiceBtn");
  const recordingStatus = document.getElementById("recordingStatus");
  if (voiceBtn) voiceBtn.classList.remove("recording");
  if (recordingStatus) recordingStatus.classList.add("hidden");
}

async function sendMessage() {
  const messageInput = document.getElementById("messageInput");
  const chatArea = document.getElementById("chatArea");
  const text = messageInput.value.trim();

  if (!text) return;

  // Append user bubble
  appendBubble(text, "user");
  messageInput.value = "";
  messageInput.style.height = "auto";

  // Typing indicator
  const typingId = appendTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        mode: currentMode,
        tier: currentTier
      })
    });

    removeTypingIndicator(typingId);

    if (!res.ok) {
      appendBubble("A yi hakuri, an samu matsalar sadarwa. Da fatan a sake gwadawa.\n(Network error occurred. Please try again.)", "bot");
      return;
    }

    const data = await res.json();
    appendBubble(data.reply, "bot", {
      grounded: data.grounded,
      lang: data.detected_language,
      engine: data.engine_used,
      model: data.model_used
    });
  } catch (err) {
    removeTypingIndicator(typingId);
    appendBubble("Could not reach GoSafe&Lux backend. Please ensure the server is running on port 8000.", "bot");
  }
}

function appendBubble(content, sender, meta = null) {
  const chatArea = document.getElementById("chatArea");
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble bubble-${sender}`;

  const textNode = document.createElement("div");
  textNode.innerText = content;
  bubble.appendChild(textNode);

  if (sender === "bot") {
    const metaDiv = document.createElement("div");
    metaDiv.className = "bubble-meta";

    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    // Audio TTS button
    const ttsBtn = document.createElement("button");
    ttsBtn.className = "tts-speak-btn";
    ttsBtn.innerHTML = "🔊 Listen";
    ttsBtn.title = "Read guidance aloud";
    ttsBtn.onclick = () => speakText(content, meta ? meta.lang : 'en');
    metaDiv.appendChild(ttsBtn);
    metaDiv.appendChild(document.createTextNode(" • "));

    if (meta) {
      const tag = document.createElement("span");
      if (meta.grounded) {
        tag.className = "badge-grounded";
        tag.innerText = "✓ Verified Data";
      } else {
        tag.className = "badge-refusal";
        tag.innerText = "⚠️ Missing Data Refusal";
      }
      metaDiv.appendChild(tag);
      metaDiv.appendChild(document.createTextNode(" • "));
    }

    const timeSpan = document.createElement("span");
    timeSpan.innerText = time;
    metaDiv.appendChild(timeSpan);

    bubble.appendChild(metaDiv);
  } else {
    const metaDiv = document.createElement("div");
    metaDiv.className = "bubble-meta";
    metaDiv.innerText = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    bubble.appendChild(metaDiv);
  }

  chatArea.appendChild(bubble);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function appendTypingIndicator() {
  const chatArea = document.getElementById("chatArea");
  const id = "typing-" + Date.now();
  const indicator = document.createElement("div");
  indicator.id = id;
  indicator.className = "chat-bubble bubble-bot";
  indicator.innerHTML = "<span style='color: #667781;'>GoSafe&Lux is searching Kano transit database...</span>";
  chatArea.appendChild(indicator);
  chatArea.scrollTop = chatArea.scrollHeight;
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

