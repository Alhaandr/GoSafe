// GoSafe&Lux Comprehensive Frontend Application Logic
// Features: Transit AI Guide, Courier Delivery Calculator & Tracking, Driver/Passenger/Waybill Registration

let currentMode = "city"; // "city" or "travel"
let currentTier = "all";  // "all", "Safe", "Lux"
let speechRecognition = null;
let isRecording = false;

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initTransitView();
  initCourierView();
  initRegistrationView();
  initSafetyView();
  initSpeech();
  initModals();
  initServiceWorker();
});

// Service Worker for offline PWA capabilities
function initServiceWorker() {
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/service-worker.js').catch(err => {
      console.log('SW registration optional:', err);
    });
  }
}

// Global Text-To-Speech Reader
function speakText(text, lang = "en") {
  if (!('speechSynthesis' in window)) {
    alert("Speech synthesis is not supported on this browser.");
    return;
  }
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.cancel();
    return;
  }

  const cleanSpeech = text
    .replace(/[#\*_`]/g, '')
    .replace(/₦/g, ' Naira ')
    .replace(/NGN/g, ' Naira ');

  const utterance = new SpeechSynthesisUtterance(cleanSpeech);
  utterance.lang = lang === "hausa" ? "ha-NG" : "en-NG";
  utterance.rate = 0.95;
  window.speechSynthesis.speak(utterance);
}

// ---------------- 1. TAB NAVIGATION ----------------
function initTabs() {
  const topTabs = document.querySelectorAll(".tab-link");
  const bottomTabs = document.querySelectorAll(".bottom-nav .nav-item");
  const panels = document.querySelectorAll(".view-panel");

  function switchTab(targetId) {
    panels.forEach(p => {
      if (p.id === targetId) p.classList.add("active");
      else p.classList.remove("active");
    });

    topTabs.forEach(t => {
      if (t.dataset.tab === targetId) t.classList.add("active");
      else t.classList.remove("active");
    });

    bottomTabs.forEach(b => {
      if (b.dataset.tab === targetId) b.classList.add("active");
      else b.classList.remove("active");
    });

    // If switching to directory or safety, refresh their data
    if (targetId === "tab-register") {
      loadDirectoryRecords();
    } else if (targetId === "tab-safety") {
      loadEmergencyHotlines();
    }
  }

  topTabs.forEach(t => {
    t.addEventListener("click", () => switchTab(t.dataset.tab));
  });

  bottomTabs.forEach(b => {
    b.addEventListener("click", () => switchTab(b.dataset.tab));
  });
}

// ---------------- 2. TRANSIT & AI GUIDE ----------------
function initTransitView() {
  const modeCityBtn = document.getElementById("modeCityBtn");
  const modeTravelBtn = document.getElementById("modeTravelBtn");
  const tierSelector = document.getElementById("tierSelector");
  const tierAllBtn = document.getElementById("tierAllBtn");
  const tierSafeBtn = document.getElementById("tierSafeBtn");
  const tierLuxBtn = document.getElementById("tierLuxBtn");
  const messageInput = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const routeSearchBtn = document.getElementById("routeSearchBtn");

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

  // Enter to send
  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener("click", sendMessage);

  // Quick Route Checker Button
  if (routeSearchBtn) {
    routeSearchBtn.addEventListener("click", performQuickRouteCheck);
  }
}

async function performQuickRouteCheck() {
  const orig = document.getElementById("routeOriginInput").value.trim();
  const dest = document.getElementById("routeDestInput").value.trim();
  const resultCard = document.getElementById("routeResultCard");

  if (!dest) {
    alert("Please enter a destination to check fare.");
    return;
  }

  resultCard.classList.remove("hidden");
  resultCard.innerHTML = "<span>Checking Kano transport database...</span>";

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: orig ? `From ${orig} to ${dest}` : `How to get to ${dest}`,
        mode: currentMode,
        tier: currentTier
      })
    });
    const data = await res.json();
    resultCard.innerHTML = `
      <h4>📍 Route Guidance: ${orig ? orig + ' ➔ ' : ''}${dest}</h4>
      <p style="white-space: pre-wrap; margin-top: 6px;">${data.reply}</p>
    `;
  } catch (err) {
    resultCard.innerHTML = "<span style='color:red;'>Could not check route. Ensure server is running.</span>";
  }
}

async function sendMessage() {
  const messageInput = document.getElementById("messageInput");
  const text = messageInput.value.trim();
  if (!text) return;

  appendBubble(text, "user");
  messageInput.value = "";
  messageInput.style.height = "auto";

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
      appendBubble("A yi hakuri, an samu matsalar sadarwa. Da fatan a sake gwadawa.\n(Network error. Please try again.)", "bot");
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
    appendBubble("Could not reach GoSafe&Lux backend server. Please verify port 8000.", "bot");
  }
}

function appendBubble(content, sender, meta = null) {
  const chatArea = document.getElementById("chatArea");
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble bubble-${sender}`;

  const textNode = document.createElement("div");
  textNode.innerText = content;
  bubble.appendChild(textNode);

  const metaDiv = document.createElement("div");
  metaDiv.className = "bubble-meta";
  const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  if (sender === "bot") {
    const ttsBtn = document.createElement("button");
    ttsBtn.className = "tts-speak-btn";
    ttsBtn.innerHTML = "🔊 Listen";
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
  }

  const timeSpan = document.createElement("span");
  timeSpan.innerText = time;
  metaDiv.appendChild(timeSpan);
  bubble.appendChild(metaDiv);

  chatArea.appendChild(bubble);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function appendTypingIndicator() {
  const chatArea = document.getElementById("chatArea");
  const id = "typing-" + Date.now();
  const indicator = document.createElement("div");
  indicator.id = id;
  indicator.className = "chat-bubble bubble-bot";
  indicator.innerHTML = "<span style='color: #64748b;'>GoSafe&Lux is searching Kano transit database...</span>";
  chatArea.appendChild(indicator);
  chatArea.scrollTop = chatArea.scrollHeight;
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ---------------- 3. COURIER & DELIVERY LOGIC ----------------
function initCourierView() {
  const serviceCityPill = document.getElementById("serviceCityPill");
  const serviceInterstatePill = document.getElementById("serviceInterstatePill");
  const destCitySelect = document.getElementById("crDestinationCity");
  const weightInput = document.getElementById("crWeightKg");
  const speedSelect = document.getElementById("crSpeedTier");
  const fragileCheckbox = document.getElementById("crIsFragile");
  const valueInput = document.getElementById("crDeclaredValue");
  const courierForm = document.getElementById("courierBookingForm");
  const trackBtn = document.getElementById("trackBtn");
  const trackInput = document.getElementById("trackInput");

  // Service toggle pills
  function setServiceType(type) {
    if (type === "city_courier") {
      serviceCityPill.classList.add("active");
      serviceInterstatePill.classList.remove("active");
      serviceCityPill.querySelector("input").checked = true;
      destCitySelect.value = "Kano";
    } else {
      serviceInterstatePill.classList.add("active");
      serviceCityPill.classList.remove("active");
      serviceInterstatePill.querySelector("input").checked = true;
      if (destCitySelect.value === "Kano") destCitySelect.value = "Abuja";
    }
    updateLiveFeeEstimate();
  }

  serviceCityPill.addEventListener("click", () => setServiceType("city_courier"));
  serviceInterstatePill.addEventListener("click", () => setServiceType("interstate_waybill"));

  // Recalculate on any input change
  [destCitySelect, weightInput, speedSelect, fragileCheckbox, valueInput].forEach(el => {
    if (el) el.addEventListener("input", updateLiveFeeEstimate);
  });

  // Initial estimate calculation
  updateLiveFeeEstimate();

  // Booking Form Submission
  courierForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const service_type = document.querySelector('input[name="service_type"]:checked').value;
    const payload = {
      service_type: service_type,
      sender_name: document.getElementById("crSenderName").value.trim(),
      sender_phone: document.getElementById("crSenderPhone").value.trim(),
      pickup_address: document.getElementById("crPickupAddress").value.trim(),
      receiver_name: document.getElementById("crReceiverName").value.trim(),
      receiver_phone: document.getElementById("crReceiverPhone").value.trim(),
      delivery_address: document.getElementById("crDeliveryAddress").value.trim(),
      destination_city: destCitySelect.value,
      package_category: document.getElementById("crPackageCategory").value,
      weight_kg: parseFloat(weightInput.value) || 1.0,
      declared_value_ngn: parseInt(valueInput.value) || 0,
      is_fragile: fragileCheckbox.checked,
      speed_tier: speedSelect.value,
      assigned_operator_or_driver: service_type === "city_courier" ? "Kano Dispatch Rider Unit" : "Interstate Motor Park Carrier",
      notes: "Booked via GoSafe&Lux Courier Portal"
    };

    try {
      const res = await fetch("/api/register/waybill", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.success) {
        showReceiptModal("Waybill / Courier Consignment Receipt", `
          <div class="receipt-card-design">
            <div class="receipt-logo-bar">
              <strong>GoSafe&Lux Courier Consignment</strong>
              <span class="badge" style="background:#ccfbf1;color:#0f766e;">CONFIRMED</span>
            </div>
            <div style="text-align:center;margin:12px 0;">
              <span style="font-size:11px;color:#64748b;">OFFICIAL TRACKING NUMBER:</span>
              <div class="receipt-code">${data.waybill.tracking_code}</div>
            </div>
            <div class="receipt-row"><span>Sender:</span><strong>${payload.sender_name} (${payload.sender_phone})</strong></div>
            <div class="receipt-row"><span>Pickup:</span><strong>${payload.pickup_address}</strong></div>
            <div class="receipt-row"><span>Receiver:</span><strong>${payload.receiver_name} (${payload.receiver_phone})</strong></div>
            <div class="receipt-row"><span>Destination:</span><strong>${payload.destination_city} (${payload.delivery_address})</strong></div>
            <div class="receipt-row"><span>Package / Weight:</span><strong>${payload.package_category} (${payload.weight_kg} kg)</strong></div>
            <div class="receipt-row"><span>Delivery Fee:</span><strong style="color:#15803d;font-size:15px;">₦${data.waybill.delivery_fee_ngn.toLocaleString()}</strong></div>
            <div class="receipt-row"><span>Status:</span><strong>${data.waybill.status}</strong></div>
            <div class="receipt-row"><span>Current Hub:</span><strong>${data.waybill.current_hub}</strong></div>
          </div>
          <p style="font-size:11px;color:#64748b;margin-top:10px;">Please present or send this tracking code to the receiver to claim the parcel.</p>
        `);
        courierForm.reset();
        updateLiveFeeEstimate();
        // Also populate tracking search
        trackInput.value = data.waybill.tracking_code;
        executeTracking(data.waybill.tracking_code);
      } else {
        alert("Booking failed. Please try again.");
      }
    } catch (err) {
      alert("Error booking courier. Check backend server.");
    }
  });

  // Tracking Action
  trackBtn.addEventListener("click", () => {
    executeTracking(trackInput.value.trim());
  });

  document.querySelectorAll(".track-code-chip").forEach(btn => {
    btn.addEventListener("click", () => {
      const code = btn.dataset.code;
      trackInput.value = code;
      executeTracking(code);
    });
  });
}

async function updateLiveFeeEstimate() {
  const serviceInput = document.querySelector('input[name="service_type"]:checked');
  const service_type = serviceInput ? serviceInput.value : "city_courier";
  const destCity = document.getElementById("crDestinationCity").value;
  const weight = parseFloat(document.getElementById("crWeightKg").value) || 1.0;
  const speed = document.getElementById("crSpeedTier").value;
  const isFragile = document.getElementById("crIsFragile").checked;
  const declaredVal = parseInt(document.getElementById("crDeclaredValue").value) || 0;

  try {
    const res = await fetch("/api/courier/estimate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        service_type: service_type,
        weight_kg: weight,
        destination_city: destCity,
        speed: speed,
        is_fragile: isFragile,
        declared_value: declaredVal
      })
    });
    const est = await res.json();
    document.getElementById("estimateTotalFee").innerText = `₦${est.total_fee_ngn.toLocaleString()}`;
    document.getElementById("breakdownWeight").innerText = `Weight: +₦${est.weight_fee_ngn.toLocaleString()}`;
    document.getElementById("breakdownSpeed").innerText = `Speed: +₦${est.speed_surcharge_ngn.toLocaleString()}`;
    document.getElementById("breakdownEta").innerText = `ETA: ${est.estimated_arrival}`;
    document.getElementById("estimateCarrier").innerText = `Recommended: ${est.recommended_carrier}`;
  } catch (err) {
    console.warn("Could not calculate live estimate", err);
  }
}

async function executeTracking(code) {
  const resultArea = document.getElementById("trackingResultArea");
  if (!code) {
    alert("Please enter a tracking code.");
    return;
  }
  resultArea.innerHTML = "<p>Retrieving waybill status...</p>";

  try {
    const res = await fetch(`/api/courier/track/${encodeURIComponent(code)}`);
    if (!res.ok) {
      resultArea.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">❌</div>
          <p>Tracking code <strong>${code}</strong> was not found in Kano Waybill Registry.</p>
        </div>
      `;
      return;
    }
    const wb = await res.json();

    let timelineHtml = "";
    if (wb.tracking_events && wb.tracking_events.length > 0) {
      timelineHtml = wb.tracking_events.map((evt, idx) => `
        <div class="timeline-step completed">
          <div class="timeline-dot"></div>
          <div class="step-status">${evt.status.replace(/_/g, ' ')}</div>
          <div class="step-loc">📍 ${evt.location}</div>
          <div class="step-desc">${evt.description}</div>
          <div class="step-time">🕒 ${evt.timestamp}</div>
        </div>
      `).join("");
    } else {
      timelineHtml = "<p>No detailed tracking events logged yet.</p>";
    }

    resultArea.innerHTML = `
      <div style="background:#f8fafc;padding:12px;border-radius:8px;border:1px solid #e2e8f0;margin-bottom:12px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <strong style="color:#0f766e;font-size:15px;">Waybill: ${wb.tracking_code}</strong>
          <span class="badge" style="background:#ccfbf1;color:#0f766e;text-transform:uppercase;">${wb.status}</span>
        </div>
        <div style="font-size:12px;color:#475569;margin-top:4px;">
          <span>From: <strong>${wb.sender_name}</strong> (${wb.pickup_address})</span><br>
          <span>To: <strong>${wb.receiver_name}</strong> (${wb.destination_city} - ${wb.delivery_address})</span><br>
          <span>Item: <strong>${wb.package_category} (${wb.weight_kg} kg)</strong> • Fee: <strong>₦${wb.delivery_fee_ngn.toLocaleString()}</strong></span>
        </div>
      </div>
      <h4>Live Shipment Timeline:</h4>
      <div class="timeline">${timelineHtml}</div>
    `;
  } catch (err) {
    resultArea.innerHTML = "<p style='color:red;'>Could not connect to tracking API.</p>";
  }
}

// ---------------- 4. REGISTRATION CENTER (DRIVER, PASSENGER, WAYBILL) ----------------
function initRegistrationView() {
  // Subtabs switching
  const subtabBtns = document.querySelectorAll(".subtab-btn");
  const subtabContents = document.querySelectorAll(".subtab-content");

  subtabBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      subtabBtns.forEach(b => b.classList.remove("active"));
      subtabContents.forEach(c => c.classList.remove("active"));

      btn.classList.add("active");
      const target = document.getElementById(btn.dataset.subtab);
      if (target) target.classList.add("active");

      if (btn.dataset.subtab === "sub-directory") {
        loadDirectoryRecords();
      }
    });
  });

  // 1. Driver Registration Form
  const driverForm = document.getElementById("driverRegForm");
  driverForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      full_name: document.getElementById("drvFullName").value.trim(),
      phone_number: document.getElementById("drvPhone").value.trim(),
      vehicle_type: document.getElementById("drvVehicleType").value,
      plate_number: document.getElementById("drvPlate").value.trim().toUpperCase(),
      union_or_badge_no: document.getElementById("drvBadge").value.trim(),
      primary_park_or_base: document.getElementById("drvBasePark").value.trim(),
      nin_number: document.getElementById("drvNin").value.trim(),
      emergency_contact: document.getElementById("drvEmergency").value.trim()
    };

    try {
      const res = await fetch("/api/register/driver", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.success) {
        showReceiptModal("Official Driver Registration Badge", `
          <div class="receipt-card-design">
            <div class="receipt-logo-bar">
              <strong>Kano Commercial Transport Service</strong>
              <span class="badge" style="background:#ccfbf1;color:#0f766e;">ACTIVE BADGE</span>
            </div>
            <div style="text-align:center;margin:12px 0;">
              <span style="font-size:11px;color:#64748b;">OFFICIAL DRIVER ID:</span>
              <div class="receipt-code">${data.driver_id}</div>
            </div>
            <div class="receipt-row"><span>Driver Name:</span><strong>${payload.full_name}</strong></div>
            <div class="receipt-row"><span>Phone:</span><strong>${payload.phone_number}</strong></div>
            <div class="receipt-row"><span>Vehicle Type:</span><strong>${payload.vehicle_type}</strong></div>
            <div class="receipt-row"><span>Plate Number:</span><strong>${payload.plate_number}</strong></div>
            <div class="receipt-row"><span>Base Station / Park:</span><strong>${payload.primary_park_or_base}</strong></div>
            <div class="receipt-row"><span>Union / Badge No:</span><strong>${payload.union_or_badge_no || 'Pending Inspection'}</strong></div>
          </div>
          <p style="font-size:11px;color:#64748b;margin-top:10px;">Display this digital badge when boarding passengers or picking up delivery consignments in Kano.</p>
        `);
        driverForm.reset();
      }
    } catch (err) {
      alert("Error registering driver. Check backend connection.");
    }
  });

  // 2. Passenger Registration Form
  const passengerForm = document.getElementById("passengerRegForm");
  passengerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      full_name: document.getElementById("psgFullName").value.trim(),
      phone_number: document.getElementById("psgPhone").value.trim(),
      email: document.getElementById("psgEmail").value.trim(),
      residential_area: document.getElementById("psgArea").value.trim(),
      frequent_route: document.getElementById("psgRoute").value.trim(),
      emergency_contact_name: document.getElementById("psgEmergName").value.trim(),
      emergency_contact_phone: document.getElementById("psgEmergPhone").value.trim()
    };

    try {
      const res = await fetch("/api/register/passenger", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.success) {
        showReceiptModal("Passenger Commuter Profile", `
          <div class="receipt-card-design">
            <div class="receipt-logo-bar">
              <strong>GoSafe&Lux Commuter Safety Pass</strong>
              <span class="badge" style="background:#dbeafe;color:#1e40af;">REGISTERED</span>
            </div>
            <div style="text-align:center;margin:12px 0;">
              <span style="font-size:11px;color:#64748b;">COMMUTER ID:</span>
              <div class="receipt-code" style="color:#2563eb;">${data.passenger_id}</div>
            </div>
            <div class="receipt-row"><span>Passenger:</span><strong>${payload.full_name}</strong></div>
            <div class="receipt-row"><span>Phone:</span><strong>${payload.phone_number}</strong></div>
            <div class="receipt-row"><span>Area / LGA:</span><strong>${payload.residential_area || 'Kano Metropolis'}</strong></div>
            <div class="receipt-row"><span>Frequent Commute:</span><strong>${payload.frequent_route || 'Various Routes'}</strong></div>
            <div class="receipt-row"><span>Next of Kin:</span><strong>${payload.emergency_contact_name} (${payload.emergency_contact_phone})</strong></div>
          </div>
          <p style="font-size:11px;color:#64748b;margin-top:10px;">Your emergency contacts are linked for fast road assistance.</p>
        `);
        passengerForm.reset();
      }
    } catch (err) {
      alert("Error registering passenger. Check backend connection.");
    }
  });

  // 3. Waybill Consignment Form
  const waybillForm = document.getElementById("waybillRegForm");
  waybillForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      service_type: document.getElementById("wbServiceType").value,
      package_category: document.getElementById("wbCategory").value,
      sender_name: document.getElementById("wbSenderName").value.trim(),
      sender_phone: document.getElementById("wbSenderPhone").value.trim(),
      pickup_address: document.getElementById("wbPickupAddress").value.trim(),
      receiver_name: document.getElementById("wbReceiverName").value.trim(),
      receiver_phone: document.getElementById("wbReceiverPhone").value.trim(),
      destination_city: document.getElementById("wbDestCity").value.trim(),
      delivery_address: document.getElementById("wbDeliveryAddress").value.trim(),
      weight_kg: parseFloat(document.getElementById("wbWeight").value) || 1.0,
      declared_value_ngn: parseInt(document.getElementById("wbValue").value) || 0,
      speed_tier: document.getElementById("wbSpeed").value,
      assigned_operator_or_driver: document.getElementById("wbCarrier").value.trim() || "Union Terminal Dispatch Desk",
      notes: document.getElementById("wbNotes").value.trim()
    };

    try {
      const res = await fetch("/api/register/waybill", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.success) {
        showReceiptModal("Official Waybill Consignment Note", `
          <div class="receipt-card-design">
            <div class="receipt-logo-bar">
              <strong>Kano Motor Park Waybill Consignment</strong>
              <span class="badge" style="background:#fef3c7;color:#b45309;">LOGGED</span>
            </div>
            <div style="text-align:center;margin:12px 0;">
              <span style="font-size:11px;color:#64748b;">OFFICIAL TRACKING CODE:</span>
              <div class="receipt-code" style="color:#d97706;">${data.waybill.tracking_code}</div>
            </div>
            <div class="receipt-row"><span>Consignor (Sender):</span><strong>${payload.sender_name} (${payload.sender_phone})</strong></div>
            <div class="receipt-row"><span>Departure Terminal:</span><strong>${payload.pickup_address}</strong></div>
            <div class="receipt-row"><span>Consignee (Receiver):</span><strong>${payload.receiver_name} (${payload.receiver_phone})</strong></div>
            <div class="receipt-row"><span>Destination:</span><strong>${payload.destination_city} - ${payload.delivery_address}</strong></div>
            <div class="receipt-row"><span>Goods Description:</span><strong>${payload.package_category} (${payload.weight_kg} kg)</strong></div>
            <div class="receipt-row"><span>Carrier / Union:</span><strong>${payload.assigned_operator_or_driver}</strong></div>
            <div class="receipt-row"><span>Calculated Fee:</span><strong style="color:#15803d;font-size:15px;">₦${data.waybill.delivery_fee_ngn.toLocaleString()}</strong></div>
          </div>
        `);
        waybillForm.reset();
      }
    } catch (err) {
      alert("Error logging waybill. Check backend connection.");
    }
  });

  // 4. Directory Search & Filters
  const dirFilterBtns = document.querySelectorAll(".dir-filter-btn");
  const dirSearchInput = document.getElementById("dirSearchInput");

  dirFilterBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      dirFilterBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      loadDirectoryRecords(btn.dataset.filter, dirSearchInput.value.trim());
    });
  });

  if (dirSearchInput) {
    dirSearchInput.addEventListener("input", () => {
      const activeFilter = document.querySelector(".dir-filter-btn.active").dataset.filter;
      loadDirectoryRecords(activeFilter, dirSearchInput.value.trim());
    });
  }
}

async function loadDirectoryRecords(filter = "all", searchQuery = "") {
  const container = document.getElementById("directoryResults");
  if (!container) return;
  container.innerHTML = "<p>Loading registered records...</p>";

  try {
    let drivers = [];
    let passengers = [];
    let waybills = [];

    if (filter === "all" || filter === "drivers") {
      const res = await fetch(`/api/register/drivers?query=${encodeURIComponent(searchQuery)}`);
      const data = await res.json();
      drivers = data.drivers || [];
    }
    if (filter === "all" || filter === "passengers") {
      const res = await fetch(`/api/register/passengers?query=${encodeURIComponent(searchQuery)}`);
      const data = await res.json();
      passengers = data.passengers || [];
    }
    if (filter === "all" || filter === "waybills") {
      const res = await fetch(`/api/register/waybills?query=${encodeURIComponent(searchQuery)}`);
      const data = await res.json();
      waybills = data.waybills || [];
    }

    if (drivers.length === 0 && passengers.length === 0 && waybills.length === 0) {
      container.innerHTML = "<p style='color:#64748b;'>No matching records found.</p>";
      return;
    }

    let cardsHtml = "";

    // Driver Cards
    drivers.forEach(d => {
      cardsHtml += `
        <div class="record-badge-card driver-badge">
          <div class="record-header">
            <span class="record-id">${d.id}</span>
            <span class="record-type-pill pill-driver">🚗 DRIVER</span>
          </div>
          <div class="record-name">${d.full_name}</div>
          <div class="record-detail">
            <span>📞 ${d.phone_number}</span><br>
            <span>🚘 ${d.vehicle_type} (${d.plate_number})</span><br>
            <span>📍 Base: ${d.primary_park_or_base}</span>
          </div>
        </div>
      `;
    });

    // Passenger Cards
    passengers.forEach(p => {
      cardsHtml += `
        <div class="record-badge-card passenger-badge">
          <div class="record-header">
            <span class="record-id">${p.id}</span>
            <span class="record-type-pill pill-passenger">👤 PASSENGER</span>
          </div>
          <div class="record-name">${p.full_name}</div>
          <div class="record-detail">
            <span>📞 ${p.phone_number}</span><br>
            <span>📍 Route: ${p.frequent_route || 'Kano Metropolis'}</span><br>
            <span>🚨 Emergency: ${p.emergency_contact_phone}</span>
          </div>
        </div>
      `;
    });

    // Waybill Cards
    waybills.forEach(w => {
      cardsHtml += `
        <div class="record-badge-card waybill-badge">
          <div class="record-header">
            <span class="record-id">${w.tracking_code}</span>
            <span class="record-type-pill pill-waybill">📦 WAYBILL (${w.status})</span>
          </div>
          <div class="record-name">${w.sender_name} ➔ ${w.receiver_name}</div>
          <div class="record-detail">
            <span>📍 To: ${w.destination_city} (${w.delivery_address})</span><br>
            <span>📦 ${w.package_category} • ${w.weight_kg}kg • ₦${w.delivery_fee_ngn.toLocaleString()}</span><br>
            <span>🏢 Hub: ${w.current_hub}</span>
          </div>
        </div>
      `;
    });

    container.innerHTML = cardsHtml;
  } catch (err) {
    container.innerHTML = "<p style='color:red;'>Failed to load directory. Check network.</p>";
  }
}

// ---------------- 5. SAFETY & EMERGENCY ----------------
function initSafetyView() {
  loadEmergencyHotlines();
}

async function loadEmergencyHotlines() {
  const grid = document.getElementById("emergencyCardsGrid");
  if (!grid) return;
  grid.innerHTML = "<p>Loading verified Kano emergency lines...</p>";

  try {
    const res = await fetch("/api/emergency");
    const data = await res.json();
    grid.innerHTML = "";
    data.contacts.forEach(c => {
      const card = document.createElement("div");
      card.className = "emerg-card";
      const primaryPhone = c.phone_numbers.split(',')[0].trim();
      card.innerHTML = `
        <h4>🚨 ${c.organization} (${c.unit_name})</h4>
        <p><strong>Jurisdiction:</strong> ${c.jurisdiction}</p>
        <p><strong>Coverage Area:</strong> ${c.coverage_area}</p>
        <a href="tel:${primaryPhone}" class="call-btn">📞 Call Emergency: ${c.phone_numbers}</a>
      `;
      grid.appendChild(card);
    });
  } catch (err) {
    grid.innerHTML = "<p>Could not load emergency hotlines.</p>";
  }
}

// ---------------- 6. SPEECH RECOGNITION ----------------
function initSpeech() {
  const voiceBtn = document.getElementById("voiceBtn");
  const recordingStatus = document.getElementById("recordingStatus");
  const cancelRecordBtn = document.getElementById("cancelRecordBtn");
  const messageInput = document.getElementById("messageInput");

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (SpeechRecognition) {
    speechRecognition = new SpeechRecognition();
    speechRecognition.continuous = false;
    speechRecognition.interimResults = false;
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
      setTimeout(() => sendMessage(), 400);
    };

    speechRecognition.onerror = (e) => {
      console.warn("Speech error:", e);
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
    voiceBtn.addEventListener("click", () => {
      alert("Microphone voice input is supported on modern browsers (Chrome/Safari). You can type directly in the text box.");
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

// ---------------- 7. MODALS ----------------
function initModals() {
  // Correction Modal
  const correctionModal = document.getElementById("correctionModal");
  const correctionModalBtn = document.getElementById("correctionModalBtn");
  const closeCorrectionModal = document.getElementById("closeCorrectionModal");
  const cancelCorrBtn = document.getElementById("cancelCorrBtn");
  const correctionForm = document.getElementById("correctionForm");

  if (correctionModalBtn) {
    correctionModalBtn.addEventListener("click", () => {
      document.getElementById("corrRouteType").value = currentMode;
      correctionModal.classList.remove("hidden");
    });
  }

  const closeCorr = () => correctionModal.classList.add("hidden");
  if (closeCorrectionModal) closeCorrectionModal.addEventListener("click", closeCorr);
  if (cancelCorrBtn) cancelCorrBtn.addEventListener("click", closeCorr);

  if (correctionForm) {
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
        alert("✅ Na gode! Your fare update has been submitted for verification.");
        correctionForm.reset();
        closeCorr();
      } catch (err) {
        alert("Error submitting correction.");
      }
    });
  }

  // Emergency Modal in header
  const emergencyModal = document.getElementById("emergencyModal");
  const emergencyBtn = document.getElementById("emergencyBtn");
  const closeEmergencyModal = document.getElementById("closeEmergencyModal");
  const closeEmergencyBtn = document.getElementById("closeEmergencyBtn");

  if (emergencyBtn) {
    emergencyBtn.addEventListener("click", async () => {
      emergencyModal.classList.remove("hidden");
      const list = document.getElementById("emergencyList");
      list.innerHTML = "<p>Loading emergency registry...</p>";
      try {
        const res = await fetch("/api/emergency");
        const data = await res.json();
        list.innerHTML = "";
        data.contacts.forEach(c => {
          const item = document.createElement("div");
          item.className = "emerg-card";
          item.style.marginBottom = "8px";
          const p = c.phone_numbers.split(',')[0].trim();
          item.innerHTML = `
            <h4>${c.organization} (${c.unit_name})</h4>
            <p>Coverage: ${c.coverage_area}</p>
            <a href="tel:${p}" class="call-btn">📞 Call: ${c.phone_numbers}</a>
          `;
          list.appendChild(item);
        });
      } catch (err) {
        list.innerHTML = "<p>Could not fetch emergency numbers.</p>";
      }
    });
  }

  const closeEmerg = () => emergencyModal.classList.add("hidden");
  if (closeEmergencyModal) closeEmergencyModal.addEventListener("click", closeEmerg);
  if (closeEmergencyBtn) closeEmergencyBtn.addEventListener("click", closeEmerg);

  // Receipt / Badge Modal
  const receiptModal = document.getElementById("receiptModal");
  const closeReceiptModal = document.getElementById("closeReceiptModal");
  const dismissReceiptBtn = document.getElementById("dismissReceiptBtn");
  const printReceiptBtn = document.getElementById("printReceiptBtn");

  const closeReceipt = () => receiptModal.classList.add("hidden");
  if (closeReceiptModal) closeReceiptModal.addEventListener("click", closeReceipt);
  if (dismissReceiptBtn) dismissReceiptBtn.addEventListener("click", closeReceipt);
  if (printReceiptBtn) {
    printReceiptBtn.addEventListener("click", () => {
      window.print();
    });
  }
}

function showReceiptModal(title, bodyHtml) {
  const modal = document.getElementById("receiptModal");
  document.getElementById("receiptTitle").innerText = title;
  document.getElementById("receiptBody").innerHTML = bodyHtml;
  modal.classList.remove("hidden");
}
