// Main Application Logic for Agro Smart Crop Advisory
let currentLang = 'en';
let currentLocation = 'General Agro-Zone';

const PRESETS = {
  rice: { N: 85.0, P: 48.0, K: 40.0, ph: 6.4, temp: 24.5, humidity: 82.0, rain: 240.0 },
  chickpea: { N: 35.0, P: 65.0, K: 80.0, ph: 6.8, temp: 19.5, humidity: 17.5, rain: 75.0 },
  cotton: { N: 118.0, P: 46.0, K: 20.0, ph: 6.8, temp: 24.0, humidity: 80.0, rain: 80.0 },
  banana: { N: 105.0, P: 82.0, K: 50.0, ph: 6.1, temp: 27.5, humidity: 81.0, rain: 110.0 }
};

document.addEventListener('DOMContentLoaded', () => {
  initTabs();
  initLanguage();
  initCatalog();
  initFertilizerCalculator();
  initDiseaseModule();
  initGpsModule();
  checkUserSession();
  // Trigger initial prediction with default values
  handlePredict();
});

// User Session Management
function checkUserSession() {
  const userJson = localStorage.getItem('agro_user');
  const loginBtn = document.getElementById('navLoginBtn');
  const userProfile = document.getElementById('navUserProfile');
  const userName = document.getElementById('navUserName');

  if (userJson) {
    try {
      const user = JSON.parse(userJson);
      if (loginBtn) loginBtn.style.display = 'none';
      if (userProfile) userProfile.style.display = 'flex';
      if (userName) userName.textContent = `👤 ${user.name} (${user.farm_location || 'Farm'})`;
      
      // Auto-set farmer location if present
      if (user.farm_location) {
        currentLocation = user.farm_location;
        const locQuery = document.getElementById('locQuery');
        if (locQuery) locQuery.value = user.farm_location;
      }
    } catch (e) {}
  } else {
    if (loginBtn) loginBtn.style.display = 'inline-block';
    if (userProfile) userProfile.style.display = 'none';
  }
}

function handleLogout() {
  localStorage.removeItem('agro_user');
  localStorage.removeItem('agro_token');
  window.location.reload();
}

// Hamburger Menu Toggle (Three horizontal lines at top-left)
function toggleMenu(event) {
  if (event && event.stopPropagation) event.stopPropagation();
  const menu = document.getElementById('collapsibleMenu');
  const btn = document.getElementById('menuToggleBtn');
  if (!menu) return;
  if (menu.style.display === 'none' || menu.style.display === '') {
    menu.style.display = 'block';
    if (btn) btn.classList.add('open');
  } else {
    menu.style.display = 'none';
    if (btn) btn.classList.remove('open');
  }
}

// Tab Navigation
function initTabs() {
  const buttons = document.querySelectorAll('.nav-btn');
  buttons.forEach(btn => {
    btn.addEventListener('click', () => {
      buttons.forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
      
      btn.classList.add('active');
      const target = document.getElementById(btn.dataset.tab);
      if (target) target.classList.add('active');

      // Close menu when option is clicked
      const menu = document.getElementById('collapsibleMenu');
      const toggleBtn = document.getElementById('menuToggleBtn');
      if (menu) menu.style.display = 'none';
      if (toggleBtn) toggleBtn.classList.remove('open');
    });
  });

  // Close menu on click outside
  document.addEventListener('click', (e) => {
    const menu = document.getElementById('collapsibleMenu');
    const toggleBtn = document.getElementById('menuToggleBtn');
    if (menu && menu.style.display === 'block') {
      if (!menu.contains(e.target) && (!toggleBtn || !toggleBtn.contains(e.target))) {
        menu.style.display = 'none';
        if (toggleBtn) toggleBtn.classList.remove('open');
      }
    }
  });
}

// Language Switcher
function initLanguage() {
  const langSelect = document.getElementById('langSelect');
  if (langSelect) {
    langSelect.addEventListener('change', (e) => {
      currentLang = e.target.value;
      applyLanguage(currentLang);
    });
  }
}

function applyLanguage(lang) {
  currentLang = lang;
  
  // RTL text direction support for Urdu (ur), Kashmiri (ks), and Sindhi (sd)
  if (lang === 'ur' || lang === 'ks' || lang === 'sd') {
    document.documentElement.dir = 'rtl';
    document.body.classList.add('rtl-mode');
  } else {
    document.documentElement.dir = 'ltr';
    document.body.classList.remove('rtl-mode');
  }

  const t = TRANSLATIONS[lang] || TRANSLATIONS['en'];
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.dataset.i18n;
    if (t[key]) {
      if (el.tagName === 'INPUT' && el.getAttribute('placeholder')) {
        el.placeholder = t[key];
      } else {
        el.textContent = t[key];
      }
    }
  });

  initCatalog(); // Re-render catalog with translated crop names
  initFertilizerCalculator(); // Re-render fertilizer dropdown with translated crop names
}

// Preset Loader
function loadPreset(key) {
  const p = PRESETS[key];
  if (!p) return;
  document.getElementById('n_val').value = p.N;
  document.getElementById('p_val').value = p.P;
  document.getElementById('k_val').value = p.K;
  document.getElementById('ph_val').value = p.ph;
  document.getElementById('temp_val').value = p.temp;
  document.getElementById('humidity_val').value = p.humidity;
  document.getElementById('rainfall_val').value = p.rain;
  handlePredict();
}

// Location & Weather Auto-Detect
function parseCoordsInput(query) {
  if (!query || typeof query !== 'string') return null;
  const trimmed = query.trim();
  const regex = /^\s*([+-]?\d+(?:\.\d+)?)\s*°?\s*([NSns])?[,\s/]+\s*([+-]?\d+(?:\.\d+)?)\s*°?\s*([EWew])?\s*$/;
  const match = trimmed.match(regex);
  if (match) {
    let lat = parseFloat(match[1]);
    const latDir = match[2];
    let lon = parseFloat(match[3]);
    const lonDir = match[4];

    if (latDir && latDir.toUpperCase() === 'S') lat = -Math.abs(lat);
    if (lonDir && lonDir.toUpperCase() === 'W') lon = -Math.abs(lon);

    if (!isNaN(lat) && !isNaN(lon) && lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180) {
      return { lat, lon };
    }
  }
  return null;
}

function promptManualCoordinates() {
  const currentCoords = `${currentGpsData.latitude.toFixed(4)}, ${currentGpsData.longitude.toFixed(4)}`;
  const input = prompt(
    "📍 Enter Farm Latitude & Longitude (e.g. 28.6139, 77.2090 or 17.3850, 78.4867):",
    currentCoords
  );
  if (!input) return;

  const coords = parseCoordsInput(input);
  if (coords) {
    const locInput = document.getElementById('locQuery');
    if (locInput) locInput.value = `${coords.lat.toFixed(4)}, ${coords.lon.toFixed(4)}`;
    updateGpsPosition(
      coords.lat,
      coords.lon,
      2.5,
      350.0,
      `Manual Coords (${coords.lat.toFixed(3)}°, ${coords.lon.toFixed(3)}°)`,
      "🎯 MANUAL PIN LOCKED"
    );
    showLocStatus(`📍 GPS locked on coordinates: ${coords.lat.toFixed(4)}°, ${coords.lon.toFixed(4)}°`);
  } else {
    alert("Invalid coordinate format. Please use format: '28.6139, 77.2090' or '28.61 N, 77.20 E'");
  }
}

async function quickLocation(name) {
  const locInput = document.getElementById('locQuery');
  if (locInput) locInput.value = name;
  await fetchCityWeather();
}

async function fetchCityWeather() {
  const locInput = document.getElementById('locQuery');
  const query = locInput ? locInput.value.trim() : '';
  if (!query) {
    promptManualCoordinates();
    return;
  }

  // Check if input is coordinates
  const coords = parseCoordsInput(query);
  if (coords) {
    showLocStatus(`📍 Locking GPS coordinates: ${coords.lat.toFixed(4)}° N, ${coords.lon.toFixed(4)}° E...`);
    await updateGpsPosition(
      coords.lat,
      coords.lon,
      3.0,
      320.0,
      `GPS (${coords.lat.toFixed(3)}°, ${coords.lon.toFixed(3)}°)`,
      "📍 MANUAL COORD LOCKED"
    );
    return;
  }

  showLocStatus(`🔍 Fetching weather and agro-data for ${query}...`);
  try {
    const res = await fetch(`/api/weather?city=${encodeURIComponent(query)}`);
    const data = await res.json();
    if (data && data.success) {
      const lat = data.latitude || currentGpsData.latitude;
      const lon = data.longitude || currentGpsData.longitude;
      await updateGpsPosition(
        lat,
        lon,
        data.accuracy || 12.0,
        data.altitude || 300.0,
        data.location,
        "📍 AGRO-ZONE LOCKED",
        data
      );
    } else {
      showLocStatus(`Location not found: ${query}`);
    }
  } catch (err) {
    showLocStatus(`Failed to fetch weather: ${err.message}`);
  }
}

// ========================================================
// LIVE LOCATION & GPS SATELLITE ENGINE
// ========================================================
let currentGpsData = {
  latitude: 17.3850,
  longitude: 78.4867,
  accuracy: 4.5,
  altitude: 542.0,
  location_name: "Hyderabad, Telangana",
  agro_climatic_zone: "Southern Plateau Semi-Arid Region",
  status: "GPS Standby"
};
let gpsWatchId = null;
let radarSweepAngle = 0;
let radarTargetOffset = { x: 0, y: 0 };
let isGpsAcquiring = false;

function initGpsModule() {
  setupRadarCanvas();
  // Auto-detect location on load with progressive fallback
  detectGPSWeather(true);
}

function setupRadarCanvas() {
  const canvas = document.getElementById('gpsRadarCanvas');
  if (!canvas) return;

  // Click on radar moves the target marker and syncs climate
  canvas.addEventListener('click', (e) => {
    const rect = canvas.getBoundingClientRect();
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const clickX = (e.clientX - rect.left) * (canvas.width / rect.width);
    const clickY = (e.clientY - rect.top) * (canvas.height / rect.height);

    radarTargetOffset.x = clickX - cx;
    radarTargetOffset.y = clickY - cy;

    // Relative offset to lat/lon degrees (approx 0.008 deg per 20px)
    const newLat = currentGpsData.latitude - ((clickY - cy) * 0.008);
    const newLon = currentGpsData.longitude + ((clickX - cx) * 0.008);
    
    updateGpsPosition(
      newLat,
      newLon,
      2.5,
      currentGpsData.altitude,
      `Radar Pin (${newLat.toFixed(3)}°, ${newLon.toFixed(3)}°)`,
      "🎯 RADAR PIN LOCKED"
    );
    showLocStatus(`🎯 Target beacon moved to Lat ${newLat.toFixed(4)}°, Lon ${newLon.toFixed(4)}°`);
  });

  // Start continuous radar animation loop
  animateRadar();
}

function animateRadar() {
  const canvas = document.getElementById('gpsRadarCanvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    const cx = w / 2;
    const cy = h / 2;
    const maxR = Math.min(cx, cy) - 8;

    // Dark slate background
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, w, h);

    // Range rings (1km, 5km, 10km)
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 1;
    [0.3, 0.6, 0.95].forEach(scale => {
      ctx.beginPath();
      ctx.arc(cx, cy, maxR * scale, 0, 2 * Math.PI);
      ctx.stroke();
    });

    // Crosshairs
    ctx.strokeStyle = '#334155';
    ctx.beginPath();
    ctx.moveTo(cx, cy - maxR);
    ctx.lineTo(cx, cy + maxR);
    ctx.moveTo(cx - maxR, cy);
    ctx.lineTo(cx + maxR, cy);
    ctx.stroke();

    // Rotating Radar Sweep Line with gradient tail
    radarSweepAngle += 0.04;
    if (radarSweepAngle > 2 * Math.PI) radarSweepAngle -= 2 * Math.PI;

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(radarSweepAngle);

    // Sweep gradient
    const grad = ctx.createLinearGradient(0, 0, maxR, 0);
    grad.addColorStop(0, 'rgba(34, 197, 94, 0.4)');
    grad.addColorStop(1, 'rgba(74, 222, 128, 0.95)');

    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, maxR, 0, -0.4, true);
    ctx.closePath();
    ctx.fillStyle = 'rgba(34, 197, 94, 0.12)';
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(maxR, 0);
    ctx.strokeStyle = grad;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();

    // Target Farm Beacon (Live GPS position)
    const tx = cx + Math.min(maxR - 10, Math.max(-maxR + 10, radarTargetOffset.x));
    const ty = cy + Math.min(maxR - 10, Math.max(-maxR + 10, radarTargetOffset.y));

    // Outer pulse ring
    const pulseR = 6 + (Math.sin(Date.now() / 200) * 3);
    ctx.beginPath();
    ctx.arc(tx, ty, pulseR, 0, 2 * Math.PI);
    ctx.strokeStyle = 'rgba(74, 222, 128, 0.7)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Solid inner beacon
    ctx.beginPath();
    ctx.arc(tx, ty, 4, 0, 2 * Math.PI);
    ctx.fillStyle = '#22c55e';
    ctx.fill();

    // HUD Status
    ctx.font = '8px monospace';
    ctx.fillStyle = '#4ade80';
    ctx.fillText('GPS LOCK: ACTIVE', 6, h - 6);
  }

  requestAnimationFrame(animateRadar);
}

async function detectGPSWeather(silent = false) {
  if (isGpsAcquiring) return;
  isGpsAcquiring = true;

  const gpsPill = document.getElementById('gpsLockPill');
  const navGps = document.getElementById('navGpsText');
  if (gpsPill) gpsPill.textContent = "🛰️ SEARCHING SATELLITES...";
  if (navGps) navGps.textContent = "📍 GPS: Acquiring...";
  if (!silent) showLocStatus("🛰️ Contacting GPS satellite constellation & network sensors...");

  // Tier 1: Hardware / High Accuracy GPS
  if (navigator.geolocation) {
    try {
      const pos = await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          resolve,
          reject,
          { enableHighAccuracy: true, timeout: 4000, maximumAge: 30000 }
        );
      });

      const lat = pos.coords.latitude;
      const lon = pos.coords.longitude;
      const acc = pos.coords.accuracy || 4.2;
      const alt = pos.coords.altitude || 350.0;

      await updateGpsPosition(lat, lon, acc, alt, null, "🟢 SATELLITE LOCKED");
      isGpsAcquiring = false;
      showLocStatus(`🟢 High-precision GPS satellite lock active! (±${acc.toFixed(1)}m precision)`);
      startGpsWatcher();
      return;
    } catch (tier1Err) {
      console.warn("Tier 1 GPS attempt failed:", tier1Err.message);

      // Tier 2: Low-Accuracy / Fast Network Triangulation (if not user permission denied)
      if (tier1Err.code !== 1) {
        try {
          const pos2 = await new Promise((resolve, reject) => {
            navigator.geolocation.getCurrentPosition(
              resolve,
              reject,
              { enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }
            );
          });
          const lat = pos2.coords.latitude;
          const lon = pos2.coords.longitude;
          const acc = pos2.coords.accuracy || 25.0;
          const alt = pos2.coords.altitude || 300.0;

          await updateGpsPosition(lat, lon, acc, alt, null, "📶 WI-FI/CELL GEO-LOCKED");
          isGpsAcquiring = false;
          showLocStatus(`📶 Wi-Fi & cellular tower triangulation locked (±${acc.toFixed(0)}m)`);
          return;
        } catch (tier2Err) {
          console.warn("Tier 2 GPS attempt failed:", tier2Err.message);
        }
      }
    }
  }

  // Tier 3: IP Geolocation via Backend
  try {
    if (!silent) showLocStatus("🌐 Accessing regional network station & IP telemetry...");
    const res = await fetch('/api/weather/ip');
    if (res.ok) {
      const data = await res.json();
      if (data && data.success && data.latitude && data.longitude) {
        await updateGpsPosition(
          data.latitude,
          data.longitude,
          18.0,
          data.altitude || 400.0,
          data.location,
          "🌐 IP NETWORK LOCKED",
          data
        );
        isGpsAcquiring = false;
        showLocStatus(`🌐 Auto-detected location: ${data.location} (${data.latitude.toFixed(2)}°N, ${data.longitude.toFixed(2)}°E)`);
        return;
      }
    }
  } catch (tier3Err) {
    console.warn("Tier 3 IP Geolocation failed:", tier3Err);
  }

  // Tier 4: Regional Agricultural Station Fallback
  try {
    const res = await fetch('/api/weather?city=telangana');
    const data = await res.json();
    await updateGpsPosition(
      data.latitude,
      data.longitude,
      45.0,
      data.altitude || 542.0,
      data.location,
      "📍 REGIONAL AGRO-FIX",
      data
    );
    showLocStatus(`📍 Agricultural station locked: ${data.location}. (Click radar or enter Lat/Lon to customize)`);
  } catch (tier4Err) {
    showLocStatus(`Location active: ${currentGpsData.location_name}`);
  } finally {
    isGpsAcquiring = false;
  }
}

function startGpsWatcher() {
  if (gpsWatchId || !navigator.geolocation) return;
  try {
    gpsWatchId = navigator.geolocation.watchPosition(
      (pos) => {
        const lat = pos.coords.latitude;
        const lon = pos.coords.longitude;
        if (Math.abs(lat - currentGpsData.latitude) > 0.0001 || Math.abs(lon - currentGpsData.longitude) > 0.0001) {
          updateGpsPosition(lat, lon, pos.coords.accuracy || 4.0, pos.coords.altitude || currentGpsData.altitude, null, "🟢 SATELLITE LOCKED");
        }
      },
      (err) => {
        console.warn("GPS watcher stopped:", err.message);
        if (gpsWatchId) {
          navigator.geolocation.clearWatch(gpsWatchId);
          gpsWatchId = null;
        }
      },
      { enableHighAccuracy: true, maximumAge: 10000, timeout: 15000 }
    );
  } catch (e) {
    console.warn("Failed to start GPS watcher:", e);
  }
}

async function updateGpsPosition(lat, lon, acc = 4.5, alt = 542.0, customName = null, lockStatusText = "🟢 SATELLITE LOCKED", preloadedData = null) {
  currentGpsData.latitude = lat;
  currentGpsData.longitude = lon;
  currentGpsData.accuracy = acc;
  currentGpsData.altitude = alt || 542.0;
  currentGpsData.status = lockStatusText;

  // Reposition Radar Beacon Offset relative to center based on coordinates
  const angle = ((lat * 31.4159) + (lon * 17.7123)) % (2 * Math.PI);
  const radius = Math.min(35, 10 + (Math.abs((lat * 100) % 25)));
  radarTargetOffset.x = Math.cos(angle) * radius;
  radarTargetOffset.y = Math.sin(angle) * radius;

  // Format latitude/longitude string
  const latStr = `${Math.abs(lat).toFixed(4)}° ${lat >= 0 ? 'N' : 'S'}`;
  const lonStr = `${Math.abs(lon).toFixed(4)}° ${lon >= 0 ? 'E' : 'W'}`;

  // Update Telemetry Panel Elements
  const coordsEl = document.getElementById('telCoords');
  const accEl = document.getElementById('telAccuracy');
  const altEl = document.getElementById('telAltitude');
  const zoneEl = document.getElementById('telZone');
  const gpsPill = document.getElementById('gpsLockPill');
  const navGps = document.getElementById('navGpsText');
  const pddLiveGps = document.getElementById('pddLiveGpsPill');

  if (coordsEl) coordsEl.textContent = `${latStr}, ${lonStr}`;
  if (accEl) {
    accEl.textContent = `± ${acc.toFixed(1)} m (${acc <= 10 ? 'High Precision' : 'Network Est'})`;
  }
  if (altEl) altEl.textContent = `${Math.round(alt)} m MSL`;
  if (gpsPill) gpsPill.textContent = lockStatusText;
  if (navGps) navGps.textContent = `📍 ${lat.toFixed(2)}°, ${lon.toFixed(2)}°`;

  if (preloadedData && preloadedData.success) {
    currentGpsData.location_name = customName || preloadedData.location;
    currentGpsData.agro_climatic_zone = preloadedData.agro_climatic_zone || "Regional Agro-Zone";
    if (zoneEl) zoneEl.textContent = currentGpsData.agro_climatic_zone;
    if (pddLiveGps) {
      pddLiveGps.textContent = `Lat ${latStr}, Lon ${lonStr} (${currentGpsData.location_name})`;
    }
    applyWeatherData(preloadedData, true);
    return;
  }

  try {
    const res = await fetch(`/api/weather?lat=${lat}&lon=${lon}`);
    const data = await res.json();
    
    currentGpsData.location_name = customName || data.location;
    currentGpsData.agro_climatic_zone = data.agro_climatic_zone || "Regional Agro-Zone";

    if (zoneEl) zoneEl.textContent = currentGpsData.agro_climatic_zone;
    if (pddLiveGps) {
      pddLiveGps.textContent = `Lat ${latStr}, Lon ${lonStr} (${currentGpsData.location_name})`;
    }

    applyWeatherData(data, true);
  } catch (err) {
    showLocStatus(`Climate sync note: ${err.message}`);
  }
}

function applyWeatherData(data, shouldAutoPredict = true) {
  if (!data || !data.success) return;
  currentLocation = data.location;
  const tempEl = document.getElementById('temp_val');
  const humEl = document.getElementById('humidity_val');
  const rainEl = document.getElementById('rainfall_val');

  if (tempEl) tempEl.value = data.temperature;
  if (humEl) humEl.value = data.humidity;
  if (rainEl) rainEl.value = data.rainfall;

  showLocStatus(`📍 ${data.location} synced! 🌡️ ${data.temperature}°C | 💧 ${data.humidity}% | 🌧️ ${data.rainfall}mm`);
  if (shouldAutoPredict) {
    handlePredict();
  }
}

function showLocStatus(msg) {
  const el = document.getElementById('locStatus');
  const txt = document.getElementById('locStatusText');
  if (el && txt) {
    el.style.display = 'block';
    txt.textContent = msg;
  }
}

// Core Prediction Handler
async function handlePredict(e) {
  if (e) e.preventDefault();
  const payload = {
    N: parseFloat(document.getElementById('n_val').value),
    P: parseFloat(document.getElementById('p_val').value),
    K: parseFloat(document.getElementById('k_val').value),
    ph: parseFloat(document.getElementById('ph_val').value),
    temperature: parseFloat(document.getElementById('temp_val').value),
    humidity: parseFloat(document.getElementById('humidity_val').value),
    rainfall: parseFloat(document.getElementById('rainfall_val').value),
    location: currentLocation
  };

  const emptyState = document.getElementById('emptyState');
  const resultContent = document.getElementById('resultContent');
  const loading = document.getElementById('loading');

  if (emptyState) emptyState.style.display = 'none';
  if (resultContent) resultContent.style.display = 'none';
  if (loading) loading.style.display = 'block';

  try {
    const response = await fetch('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    renderResult(data);
  } catch (err) {
    if (typeof CROPS_DATA !== 'undefined' && Array.isArray(CROPS_DATA) && CROPS_DATA.length > 0) {
      renderResult(buildStaticPredictionFallback(payload));
    } else {
      console.warn("Prediction API unavailable:", err);
    }
  } finally {
    if (loading) loading.style.display = 'none';
  }
}

function buildStaticPredictionFallback(payload) {
  const scored = CROPS_DATA.map(c => {
    const id = c.ideal || {};
    const dist =
      Math.abs((payload.N || 0) - (id.N || 0)) / 100 +
      Math.abs((payload.P || 0) - (id.P || 0)) / 80 +
      Math.abs((payload.K || 0) - (id.K || 0)) / 100 +
      Math.abs((payload.ph || 6.5) - (id.ph || 6.5)) / 2 +
      Math.abs((payload.temperature || 25) - (id.temp || 25)) / 15 +
      Math.abs((payload.humidity || 70) - (id.humidity || 70)) / 40 +
      Math.abs((payload.rainfall || 100) - (id.rain || 100)) / 150;
    const conf = Math.max(15, Math.min(98.5, Number((100 / (1 + dist * 0.45)).toFixed(2))));
    return { cropObj: c, conf };
  }).sort((a, b) => b.conf - a.conf);

  const top = scored[0].cropObj;
  const alts = scored.slice(1, 3).map(s => ({
    crop: s.cropObj.name,
    confidence: s.conf,
    details: { season: s.cropObj.season, water: s.cropObj.water || 'Moderate' }
  }));

  const ideal = top.ideal || {};
  return {
    recommended_crop: top.name,
    confidence: scored[0].conf,
    location: payload.location || currentLocation,
    crop_profile: {
      season: top.season,
      water: top.water || 'Moderate',
      duration: top.duration,
      soil: top.soil
    },
    alternative_crops: alts,
    suitability_analysis: {
      parameters: {
        N: { label: 'Nitrogen (N)', actual: payload.N, ideal_min: Math.max(0, Math.round((ideal.N || 50) * 0.8)), ideal_max: Math.round((ideal.N || 50) * 1.2), status: 'Optimal' },
        P: { label: 'Phosphorus (P)', actual: payload.P, ideal_min: Math.max(0, Math.round((ideal.P || 40) * 0.8)), ideal_max: Math.round((ideal.P || 40) * 1.2), status: 'Optimal' },
        K: { label: 'Potassium (K)', actual: payload.K, ideal_min: Math.max(0, Math.round((ideal.K || 40) * 0.8)), ideal_max: Math.round((ideal.K || 40) * 1.2), status: 'Optimal' },
        ph: { label: 'Soil pH', actual: payload.ph, ideal_min: Number(((ideal.ph || 6.5) - 0.5).toFixed(1)), ideal_max: Number(((ideal.ph || 6.5) + 0.5).toFixed(1)), status: 'Optimal' }
      },
      agronomic_advisory: [
        `Client-side agronomic profile matched for ${top.name} (${top.season}).`,
        `Recommended soil: ${top.soil || 'Well-drained loamy soil'}.`
      ]
    }
  };
}

// Render Results & Graphs
function renderResult(data) {
  const resultContent = document.getElementById('resultContent');
  if (resultContent) resultContent.style.display = 'block';

  document.getElementById('recCropName').textContent = data.recommended_crop;
  document.getElementById('recConfidence').textContent = `${data.confidence}%`;
  
  const locTag = document.getElementById('recLocationTag');
  if (locTag) locTag.textContent = `📍 ${data.location || currentLocation}`;

  const prof = data.crop_profile || {};
  document.getElementById('recSeason').textContent = prof.season || 'Standard Season';
  document.getElementById('recWater').textContent = prof.water || 'Moderate';
  document.getElementById('recDuration').textContent = prof.duration || '90-120 days';
  document.getElementById('recSoil').textContent = prof.soil || 'Loamy soil';

  // 1. Probability Bars Graph
  const probContainer = document.getElementById('cropProbabilityBars');
  if (probContainer) {
    probContainer.innerHTML = '';
    const allCrops = [
      { crop: data.recommended_crop, conf: data.confidence, cls: 'fill-rank-1', rank: '🏆 1st' },
      ...(data.alternative_crops || []).map((alt, i) => ({
        crop: alt.crop,
        conf: alt.confidence,
        cls: i === 0 ? 'fill-rank-2' : 'fill-rank-3',
        rank: `#${i + 2}`
      }))
    ];

    allCrops.forEach(item => {
      const row = document.createElement('div');
      row.className = 'prob-row';
      row.innerHTML = `
        <div class="prob-header">
          <span>${item.rank} ${item.crop}</span>
          <span>${item.conf}%</span>
        </div>
        <div class="prob-track">
          <div class="prob-fill ${item.cls}" style="width: ${Math.max(item.conf, 3)}%"></div>
        </div>
      `;
      probContainer.appendChild(row);
    });
  }

  // 2. Soil Nutrients Grid Graph
  const nutContainer = document.getElementById('nutrientGridBars');
  if (nutContainer) {
    nutContainer.innerHTML = '';
    const params = data.suitability_analysis?.parameters || {};
    const keyParams = ['N', 'P', 'K', 'ph'];
    keyParams.forEach(k => {
      const p = params[k];
      if (!p) return;
      const cell = document.createElement('div');
      cell.className = 'nut-cell';
      const isOpt = p.status === 'Optimal';
      cell.innerHTML = `
        <div class="nut-name">${p.label.split(' ')[0]}</div>
        <div class="nut-val">${p.actual}</div>
        <div class="nut-ideal">Ideal: ${p.ideal_min || '-'}-${p.ideal_max || '-'}</div>
        <span class="${isOpt ? 'tag-optimal' : 'tag-deficient'}">${isOpt ? '✓ Optimal' : '⚠️ ' + p.status.split('/')[0]}</span>
      `;
      nutContainer.appendChild(cell);
    });
  }

  // 3. Alternative Crops List
  const altContainer = document.getElementById('alternativesList');
  if (altContainer) {
    altContainer.innerHTML = '';
    (data.alternative_crops || []).forEach((alt, idx) => {
      const card = document.createElement('div');
      card.className = 'spec-tile';
      card.style.marginBottom = '6px';
      card.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:700;">#${idx + 2} ${alt.crop}</span>
          <span style="font-size:0.8rem; font-weight:700; color:var(--primary);">${alt.confidence}% Match</span>
        </div>
        <div style="font-size:0.75rem; color:var(--text-muted); margin-top:2px;">
          Season: ${alt.details.season || 'N/A'} | Water: ${alt.details.water || 'Moderate'}
        </div>
      `;
      altContainer.appendChild(card);
    });
  }

  // 4. Advisory Tips
  const advList = document.getElementById('advisoryList');
  if (advList) {
    advList.innerHTML = '';
    const tips = data.suitability_analysis?.agronomic_advisory || [];
    tips.forEach(tip => {
      const li = document.createElement('li');
      li.textContent = tip;
      advList.appendChild(li);
    });
  }
}

// Crop Catalog Explorer
let activeCatalogCategory = 'all';

function initCatalog() {
  const container = document.getElementById('catalogGrid') || document.getElementById('cropGridContainer');
  if (!container || typeof CROPS_DATA === 'undefined') return;

  filterCatalog();
}

function filterCategory(cat, btn) {
  activeCatalogCategory = (cat || 'all').toLowerCase();
  const chips = document.querySelectorAll('.chips-row .chip');
  chips.forEach(c => c.classList.remove('active'));
  if (btn) btn.classList.add('active');
  filterCatalog();
}

function filterCatalog() {
  const searchInput = document.getElementById('catalogSearch');
  const q = (searchInput?.value || '').trim().toLowerCase();
  const cat = activeCatalogCategory || 'all';

  if (typeof CROPS_DATA === 'undefined') return;

  const filtered = CROPS_DATA.filter(c => {
    let nameMatch = c.name.toLowerCase().includes(q) || 
                    (c.id && c.id.toLowerCase().includes(q)) ||
                    (c.season && c.season.toLowerCase().includes(q)) || 
                    (c.soil && c.soil.toLowerCase().includes(q));
    if (!nameMatch && c.names) {
      nameMatch = Object.values(c.names).some(val => val && val.toLowerCase().includes(q));
    }
    const catMatch = cat === 'all' || 
                     c.category.toLowerCase().includes(cat) || 
                     (cat === 'cash crop' && (c.category.toLowerCase().includes('cash') || c.category.toLowerCase().includes('commercial')));
    return (!q || nameMatch) && catMatch;
  });
  renderCatalogCards(filtered);
}

window.filterCategory = filterCategory;
window.filterCatalog = filterCatalog;

function renderCatalogCards(crops) {
  const container = document.getElementById('catalogGrid') || document.getElementById('cropGridContainer');
  if (!container) return;
  container.innerHTML = '';

  if (crops.length === 0) {
    container.innerHTML = '<div style="grid-column: 1/-1; text-align:center; padding:40px; color:var(--text-muted);">No matching crops found.</div>';
    return;
  }

  crops.forEach(c => {
    const card = document.createElement('div');
    card.className = 'crop-card';
    
    // Choose name based on current language
    let localizedName = c.name;
    if (c.names && c.names[currentLang]) {
      localizedName = currentLang === 'en' ? c.name : `${c.names[currentLang]} (${c.name})`;
    } else if (currentLang === 'hi' && c.hindi) {
      localizedName = `${c.hindi} (${c.name})`;
    } else if (currentLang === 'te' && c.telugu) {
      localizedName = `${c.telugu} (${c.name})`;
    }

    card.innerHTML = `
      <div class="crop-card-header">
        <div class="crop-card-title">${localizedName}</div>
        <span class="crop-category-badge">${c.category}</span>
      </div>
      <p class="crop-desc">${c.desc}</p>
      <div class="crop-nut-row" style="margin-bottom:6px;">
        <span>🌱 Season: <b>${c.season}</b></span>
        <span>⏱️ <b>${c.duration}</b></span>
      </div>
      <div class="crop-nut-row">
        <span>N: <b>${c.ideal.N}</b> | P: <b>${c.ideal.P}</b> | K: <b>${c.ideal.K}</b></span>
        <span>pH: <b>${c.ideal.ph}</b> | 🌧️ <b>${c.ideal.rain}mm</b></span>
      </div>
      <button type="button" class="btn-print" style="margin-top:10px; padding:6px; font-size:0.8rem;" onclick="loadCropBenchmark('${c.id}')">
        🧪 Load Benchmark into Form
      </button>
    `;
    container.appendChild(card);
  });
}

function loadCropBenchmark(cropId) {
  const crop = CROPS_DATA.find(c => c.id === cropId);
  if (!crop) return;
  document.getElementById('n_val').value = crop.ideal.N;
  document.getElementById('p_val').value = crop.ideal.P;
  document.getElementById('k_val').value = crop.ideal.K;
  document.getElementById('ph_val').value = crop.ideal.ph;
  document.getElementById('temp_val').value = crop.ideal.temp;
  document.getElementById('humidity_val').value = crop.ideal.humidity;
  document.getElementById('rainfall_val').value = crop.ideal.rain;
  
  // Switch to Advisor tab
  const advBtn = document.querySelector('[data-tab="tab-advisor"]');
  if (advBtn) advBtn.click();
  handlePredict();
}

// Fertilizer Dosage Calculator
function initFertilizerCalculator() {
  const cropSelect = document.getElementById('fertCropSelect');
  if (cropSelect && typeof CROPS_DATA !== 'undefined') {
    const prevVal = cropSelect.value;
    cropSelect.innerHTML = '';
    CROPS_DATA.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c.id;
      let label = c.name;
      if (c.names && c.names[currentLang] && currentLang !== 'en') {
        label = `${c.names[currentLang]} (${c.name})`;
      } else if (currentLang === 'hi' && c.hindi) {
        label = `${c.hindi} (${c.name})`;
      } else if (currentLang === 'te' && c.telugu) {
        label = `${c.telugu} (${c.name})`;
      }
      opt.textContent = `${label} - ${c.category}`;
      cropSelect.appendChild(opt);
    });
    if (prevVal) cropSelect.value = prevVal;
  }
}

function calculateFertilizers() {
  const cropId = document.getElementById('fertCropSelect').value;
  const area = parseFloat(document.getElementById('fertArea').value) || 1.0;
  const unit = document.getElementById('fertUnit').value; // 'acre' or 'hectare'
  
  const factor = unit === 'acre' ? 0.4047 : 1.0; // convert to hectares for standard kg/ha
  const effectiveHa = area * factor;

  const currentN = parseFloat(document.getElementById('n_val').value) || 0;
  const currentP = parseFloat(document.getElementById('p_val').value) || 0;
  const currentK = parseFloat(document.getElementById('k_val').value) || 0;

  const crop = CROPS_DATA.find(c => c.id === cropId);
  if (!crop) return;

  const defN = Math.max(0, crop.ideal.N - currentN);
  const defP = Math.max(0, crop.ideal.P - currentP);
  const defK = Math.max(0, crop.ideal.K - currentK);

  // Commercial fertilizers:
  // Urea contains 46% Nitrogen
  // DAP contains 18% Nitrogen and 46% Phosphorus
  // MOP contains 60% Potassium
  const dapKg = Math.round((defP / 0.46) * effectiveHa);
  const nFromDAP = dapKg * 0.18;
  const remainingN = Math.max(0, (defN * effectiveHa) - nFromDAP);
  const ureaKg = Math.round(remainingN / 0.46);
  const mopKg = Math.round((defK / 0.60) * effectiveHa);

  document.getElementById('fertUreaDose').textContent = `${ureaKg} kg`;
  document.getElementById('fertDAPDose').textContent = `${dapKg} kg`;
  document.getElementById('fertMOPDose').textContent = `${mopKg} kg`;
  document.getElementById('fertResultSummary').textContent = 
    `Recommended for ${area} ${unit} of ${crop.name} to bridge nutrient deficit.`;
}

// Fertilizer Form Submit Handler
async function handleFertilizerCalc(event) {
  if (event) event.preventDefault();
  const crop = document.getElementById('fert_crop').value;
  const area = parseFloat(document.getElementById('fert_area').value) || 1.0;
  const unit = document.getElementById('fert_unit').value;
  const current_n = parseFloat(document.getElementById('fert_n').value) || 0;
  const current_p = parseFloat(document.getElementById('fert_p').value) || 0;
  const current_k = parseFloat(document.getElementById('fert_k').value) || 0;

  try {
    const res = await fetch('/api/fertilizer/calculate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        crop: crop,
        area: area,
        unit: unit,
        N_current: current_n,
        P_current: current_p,
        K_current: current_k
      })
    });
    if (!res.ok) throw new Error('Fertilizer calculation failed');
    const data = await res.json();

    const fertRes = document.getElementById('fertResults');
    if (fertRes) fertRes.style.display = 'block';
    
    const doseSummary = document.getElementById('doseFieldSummary');
    if (doseSummary) doseSummary.textContent = `${data.area} ${data.unit} of ${data.crop}`;
    
    const ureaEl = document.getElementById('doseUrea');
    if (ureaEl) ureaEl.textContent = `${data.urea_kg} kg`;
    
    const dapEl = document.getElementById('doseDap');
    if (dapEl) dapEl.textContent = `${data.dap_kg} kg`;
    
    const mopEl = document.getElementById('doseMop');
    if (mopEl) mopEl.textContent = `${data.mop_kg} kg`;
    
    const sumEl = document.getElementById('fertSummaryText');
    if (sumEl) sumEl.textContent = data.summary;
  } catch (err) {
    if (typeof CROPS_DATA !== 'undefined' && Array.isArray(CROPS_DATA)) {
      const cropObj = CROPS_DATA.find(c => c.id === crop.toLowerCase()) || CROPS_DATA[0];
      const factor = unit === 'acre' ? 0.4047 : 1.0;
      const effectiveHa = area * factor;
      const defN = Math.max(0, (cropObj?.ideal?.N || 80) - current_n);
      const defP = Math.max(0, (cropObj?.ideal?.P || 40) - current_p);
      const defK = Math.max(0, (cropObj?.ideal?.K || 40) - current_k);
      const dapKg = Math.round((defP / 0.46) * effectiveHa);
      const remN = Math.max(0, (defN * effectiveHa) - dapKg * 0.18);
      const ureaKg = Math.round(remN / 0.46);
      const mopKg = Math.round((defK / 0.60) * effectiveHa);
      const fertRes = document.getElementById('fertResults');
      if (fertRes) fertRes.style.display = 'block';
      const doseSummary = document.getElementById('doseFieldSummary');
      if (doseSummary) doseSummary.textContent = `${area} ${unit} of ${cropObj?.name || crop}`;
      const ureaEl = document.getElementById('doseUrea');
      if (ureaEl) ureaEl.textContent = `${ureaKg} kg`;
      const dapEl = document.getElementById('doseDap');
      if (dapEl) dapEl.textContent = `${dapKg} kg`;
      const mopEl = document.getElementById('doseMop');
      if (mopEl) mopEl.textContent = `${mopKg} kg`;
      const sumEl = document.getElementById('fertSummaryText');
      if (sumEl) sumEl.textContent = `Recommended dosage for ${area} ${unit} of ${cropObj?.name || crop}: ${ureaKg} kg Urea, ${dapKg} kg DAP, ${mopKg} kg MOP.`;
    } else {
      console.error('Fertilizer calculation error:', err);
    }
  }
}

// ========================================================
// REAL-TIME PLANT DISEASE DETECTION (PDD) MODULE
// ========================================================
let pddStream = null;
let autoScanTimer = null;
let currentUploadedBase64 = null;
let isPddAnalyzing = false;

function initDiseaseModule() {
  loadSampleLeaves();
  setupDropzone();
}

// Mode Switcher: Camera | Upload | Samples
function setPddMode(mode) {
  const camBtn = document.getElementById('pddModeCamBtn');
  const uploadBtn = document.getElementById('pddModeUploadBtn');
  const samplesBtn = document.getElementById('pddModeSamplesBtn');

  const camView = document.getElementById('pddViewCamera');
  const uploadView = document.getElementById('pddViewUpload');
  const samplesView = document.getElementById('pddViewSamples');

  [camBtn, uploadBtn, samplesBtn].forEach(b => b && b.classList.remove('active'));
  [camView, uploadView, samplesView].forEach(v => v && (v.style.display = 'none'));

  if (mode === 'camera') {
    if (camBtn) camBtn.classList.add('active');
    if (camView) camView.style.display = 'block';
  } else if (mode === 'upload') {
    if (uploadBtn) uploadBtn.classList.add('active');
    if (uploadView) uploadView.style.display = 'block';
  } else if (mode === 'samples') {
    if (samplesBtn) samplesBtn.classList.add('active');
    if (samplesView) samplesView.style.display = 'block';
  }
}

// Live Camera Controls
async function startCamera() {
  const video = document.getElementById('pddVideo');
  const placeholder = document.getElementById('camPlaceholder');
  const hud = document.getElementById('camHud');
  const btnStart = document.getElementById('btnStartCamera');
  const btnSnap = document.getElementById('btnSnapAnalyze');
  const btnStop = document.getElementById('btnStopCamera');

  try {
    const constraints = {
      video: {
        facingMode: { ideal: 'environment' },
        width: { ideal: 640 },
        height: { ideal: 480 }
      },
      audio: false
    };

    pddStream = await navigator.mediaDevices.getUserMedia(constraints);
    if (video) {
      video.srcObject = pddStream;
      video.style.display = 'block';
    }
    if (placeholder) placeholder.style.display = 'none';
    if (hud) hud.style.display = 'flex';
    if (btnStart) btnStart.style.display = 'none';
    if (btnSnap) btnSnap.style.display = 'inline-flex';
    if (btnStop) btnStop.style.display = 'inline-flex';

  } catch (err) {
    console.error('Camera access error:', err);
    alert('Camera access unavailable or declined. Please use "Upload Photo" or "Sample Leaves" tab for image analysis.');
  }
}

function stopCamera() {
  if (pddStream) {
    pddStream.getTracks().forEach(track => track.stop());
    pddStream = null;
  }
  const video = document.getElementById('pddVideo');
  const placeholder = document.getElementById('camPlaceholder');
  const hud = document.getElementById('camHud');
  const btnStart = document.getElementById('btnStartCamera');
  const btnSnap = document.getElementById('btnSnapAnalyze');
  const btnStop = document.getElementById('btnStopCamera');
  const chkAuto = document.getElementById('chkAutoScan');

  if (video) video.style.display = 'none';
  if (placeholder) placeholder.style.display = 'block';
  if (hud) hud.style.display = 'none';
  if (btnStart) btnStart.style.display = 'inline-flex';
  if (btnSnap) btnSnap.style.display = 'none';
  if (btnStop) btnStop.style.display = 'none';
  if (chkAuto) chkAuto.checked = false;
  if (autoScanTimer) {
    clearInterval(autoScanTimer);
    autoScanTimer = null;
  }
}

function captureAndAnalyze() {
  const video = document.getElementById('pddVideo');
  if (!video || !pddStream) return;

  const canvas = document.getElementById('pddCanvas');
  canvas.width = video.videoWidth || 320;
  canvas.height = video.videoHeight || 320;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  const base64Img = canvas.toDataURL('image/jpeg', 0.85);
  executeDiseaseDiagnosis(base64Img);
}

function toggleAutoScan(enabled) {
  if (enabled) {
    if (!pddStream) {
      startCamera().then(() => {
        autoScanTimer = setInterval(() => {
          if (!isPddAnalyzing) captureAndAnalyze();
        }, 3000);
      });
    } else {
      autoScanTimer = setInterval(() => {
        if (!isPddAnalyzing) captureAndAnalyze();
      }, 3000);
    }
  } else {
    if (autoScanTimer) {
      clearInterval(autoScanTimer);
      autoScanTimer = null;
    }
  }
}

// Drag & Drop / File Upload
function setupDropzone() {
  const dropzone = document.getElementById('leafDropzone');
  if (!dropzone) return;

  ['dragenter', 'dragover'].forEach(name => {
    dropzone.addEventListener(name, (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
  });

  ['dragleave', 'drop'].forEach(name => {
    dropzone.addEventListener(name, (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
    });
  });

  dropzone.addEventListener('drop', (e) => {
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  });
}

function handleFileSelected(file) {
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (e) => {
    currentUploadedBase64 = e.target.result;
    const preview = document.getElementById('uploadPreviewImg');
    const analyzeBtn = document.getElementById('btnAnalyzeUploaded');
    if (preview) {
      preview.src = currentUploadedBase64;
      preview.style.display = 'block';
    }
    if (analyzeBtn) {
      analyzeBtn.style.display = 'block';
    }
  };
  reader.readAsDataURL(file);
}

function analyzeUploadedImage() {
  if (!currentUploadedBase64) return;
  executeDiseaseDiagnosis(currentUploadedBase64);
}

// Sample Leaves Demo
async function loadSampleLeaves() {
  const container = document.getElementById('sampleGridContainer');
  if (!container) return;

  try {
    const res = await fetch('/api/disease/samples');
    if (!res.ok) return;
    const samples = await res.json();
    
    container.innerHTML = '';
    samples.forEach(sample => {
      const card = document.createElement('div');
      card.className = 'sample-card';
      card.onclick = (e) => loadSampleAndDiagnose(sample, card);

      card.innerHTML = `
        <img src="${sample.thumbnail_url}" class="sample-thumb" alt="${sample.label}">
        <div class="sample-label">${sample.label}</div>
        <div class="sample-crop">${sample.crop}</div>
      `;
      container.appendChild(card);
    });
  } catch (err) {
    console.error('Failed loading sample library:', err);
  }
}

async function loadSampleAndDiagnose(sample, cardEl) {
  // Highlight active sample card
  document.querySelectorAll('.sample-card').forEach(c => c.classList.remove('active'));
  if (cardEl) cardEl.classList.add('active');

  // Fetch the sample image data
  try {
    const res = await fetch(sample.thumbnail_url);
    const blob = await res.blob();
    const reader = new FileReader();
    reader.onloadend = () => {
      const base64Data = reader.result;
      // Auto-set crop hint if sample specifies crop
      const cropHint = document.getElementById('pddCropHint');
      if (cropHint && sample.crop && sample.crop !== 'Universal') {
        const match = Array.from(cropHint.options).find(o => o.value.toLowerCase() === sample.crop.toLowerCase());
        if (match) cropHint.value = match.value;
      }
      executeDiseaseDiagnosis(base64Data);
    };
    reader.readAsDataURL(blob);
  } catch (err) {
    console.error('Error loading sample leaf:', err);
  }
}

// Main Diagnosis Execution Engine
async function executeDiseaseDiagnosis(base64Image) {
  if (isPddAnalyzing) return;
  isPddAnalyzing = true;

  const emptyState = document.getElementById('pddEmptyState');
  const loadingState = document.getElementById('pddLoadingState');
  const resultsContent = document.getElementById('pddResultsContent');
  const cropHintSelect = document.getElementById('pddCropHint');
  const hint = cropHintSelect ? cropHintSelect.value : 'auto';

  if (emptyState) emptyState.style.display = 'none';
  if (loadingState) loadingState.style.display = 'block';
  if (resultsContent) resultsContent.style.display = 'none';

  try {
    const res = await fetch('/api/disease/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        image_base64: base64Image,
        crop_hint: hint,
        location_data: currentGpsData
      })
    });

    if (!res.ok) {
      throw new Error(`Diagnostic server responded with status: ${res.status}`);
    }

    const data = await res.json();
    renderDiseaseResults(data, base64Image);

  } catch (err) {
    console.error('Diagnosis request error:', err);
    alert('Diagnosis failed: ' + err.message);
  } finally {
    isPddAnalyzing = false;
    if (loadingState) loadingState.style.display = 'none';
  }
}

// Render Results View
function renderDiseaseResults(data, originalImage) {
  const resultsContent = document.getElementById('pddResultsContent');
  if (resultsContent) resultsContent.style.display = 'block';

  // Hero Banner
  const hero = document.getElementById('pddHeroBanner');
  const heroTag = document.getElementById('pddHeroTag');
  const nameEl = document.getElementById('pddDiseaseName');
  const sciEl = document.getElementById('pddScientificName');
  const cropEl = document.getElementById('pddHostCrop');
  const pathogenEl = document.getElementById('pddPathogen');
  const severityEl = document.getElementById('pddSeverity');

  if (data.is_healthy) {
    if (hero) hero.className = 'disease-hero healthy';
    if (heroTag) heroTag.textContent = '🟢 HEALTHY FOLIAGE (CLEAN CANOPY)';
  } else {
    if (hero) hero.className = 'disease-hero infected';
    if (heroTag) heroTag.textContent = `🔴 DISEASE DETECTED • ${data.severity}`;
  }

  if (nameEl) nameEl.textContent = data.disease_name;
  if (sciEl) sciEl.textContent = data.scientific_name || '';
  if (cropEl) cropEl.textContent = data.crop_affected;
  if (pathogenEl) pathogenEl.textContent = data.pathogen_type;
  if (severityEl) severityEl.textContent = data.severity;

  // Live GPS Field Inspection Tag
  const geoTagBadge = document.getElementById('pddGeoTagBadge');
  const reportGpsCoords = document.getElementById('pddReportGpsCoords');
  const reportGpsLoc = document.getElementById('pddReportGpsLoc');
  if (geoTagBadge && reportGpsCoords && reportGpsLoc) {
    if (data.location_tag) {
      reportGpsCoords.textContent = `Lat ${data.location_tag.latitude.toFixed(4)}° N, Lon ${data.location_tag.longitude.toFixed(4)}° E`;
      reportGpsLoc.textContent = `${data.location_tag.location_name}`;
    } else {
      reportGpsCoords.textContent = `Lat ${currentGpsData.latitude.toFixed(4)}° N, Lon ${currentGpsData.longitude.toFixed(4)}° E`;
      reportGpsLoc.textContent = `${currentGpsData.location_name}`;
    }
    geoTagBadge.style.display = 'inline-block';
  }

  // Visual Images: Original vs AI Lesion Overlay
  const origImg = document.getElementById('imgOriginalCapture');
  const overlayImg = document.getElementById('imgAnnotatedOverlay');
  if (origImg) origImg.src = originalImage;
  if (overlayImg) overlayImg.src = data.annotated_image || originalImage;

  // Metric Tiles
  const confEl = document.getElementById('pddConfidenceVal');
  const areaEl = document.getElementById('pddLesionCoverageVal');
  const greenEl = document.getElementById('pddGreenTissueVal');
  const timeEl = document.getElementById('pddScanTimeVal');

  if (confEl) confEl.textContent = `${data.confidence}%`;
  if (areaEl) areaEl.textContent = `${data.affected_area_pct}%`;
  if (greenEl) greenEl.textContent = `${data.green_tissue_pct}%`;
  if (timeEl) timeEl.textContent = data.processed_timestamp;

  // Top Matches List
  const matchesList = document.getElementById('pddTopMatchesList');
  if (matchesList && data.top_matches) {
    matchesList.innerHTML = '';
    data.top_matches.forEach(m => {
      const row = document.createElement('div');
      row.className = 'prob-row';
      row.innerHTML = `
        <div class="prob-header">
          <span>${m.name} (${m.crop})</span>
          <span style="color:var(--primary); font-weight:800;">${m.confidence}%</span>
        </div>
        <div class="prob-track">
          <div class="prob-fill" style="width: ${Math.min(100, m.confidence)}%; background: ${m.disease_id === 'healthy_leaf' ? '#16a34a' : '#ea580c'};"></div>
        </div>
      `;
      matchesList.appendChild(row);
    });
  }

  // Prescriptions: Organic, Chemical, Preventive
  renderRxList('rxOrganicList', data.organic_remedies, 'organic');
  renderRxList('rxChemicalList', data.chemical_remedies, 'chemical');
  renderRxList('rxPreventiveList', data.preventive_measures, 'preventive');

  // Advanced Computer Vision Graphs & Diagrams
  if (data.tissue_composition) {
    renderTissueDonutChart(data.tissue_composition, data.is_healthy);
  }
  if (data.spectral_histogram) {
    renderSpectralHistogram(data.spectral_histogram);
  }
  if (data.lifecycle_stage) {
    renderLifecycleDiagram(data.lifecycle_stage, data.is_healthy);
  }
  if (data.decision_matrix) {
    renderDecisionFlowDiagram(data.decision_matrix, data.disease_name, data.severity, data.is_healthy);
  }

  // Status Pill
  const pill = document.getElementById('pddStatusPill');
  if (pill) {
    pill.style.display = 'inline-block';
    pill.textContent = `Scanned at ${data.processed_timestamp.split(' ')[1]}`;
  }
}

// ========================================================
// ADVANCED IMAGE ANALYSIS GRAPH & DIAGRAM RENDERERS
// ========================================================

// 1. Leaf Tissue Health Donut Chart & Legend
function renderTissueDonutChart(composition, isHealthy) {
  const container = document.getElementById('tissueDonutSvgContainer');
  const legend = document.getElementById('tissueLegendContainer');
  if (!container || !legend || !composition) return;

  const healthy = composition.healthy_pct || 0;
  const necrotic = composition.necrotic_pct || 0;
  const chlorosis = composition.chlorosis_pct || 0;
  const blight = composition.water_soaked_pct || 0;

  // Donut geometry: radius 60, circumference 2 * PI * 60 = 376.99
  const r = 60;
  const c = 2 * Math.PI * r;

  const hLen = (healthy / 100) * c;
  const nLen = (necrotic / 100) * c;
  const chLen = (chlorosis / 100) * c;
  const bLen = (blight / 100) * c;

  // Offsets
  let offset = 0;
  const hOff = -offset;
  offset += hLen;
  const nOff = -offset;
  offset += nLen;
  const chOff = -offset;
  offset += chLen;
  const bOff = -offset;

  const centerVal = isHealthy ? `${healthy}%` : `${Math.round(necrotic + chlorosis + blight)}%`;
  const centerColor = isHealthy ? '#16a34a' : '#dc2626';
  const centerLabel = isHealthy ? 'HEALTHY' : 'LESION AREA';

  container.innerHTML = `
    <svg class="donut-svg" width="160" height="160" viewBox="0 0 160 160">
      <circle cx="80" cy="80" r="${r}" fill="none" stroke="#f1f5f9" stroke-width="20" />
      <circle cx="80" cy="80" r="${r}" fill="none" stroke="#16a34a" stroke-width="20"
        stroke-dasharray="${hLen} ${c - hLen}" stroke-dashoffset="${hOff}" stroke-linecap="round" />
      <circle cx="80" cy="80" r="${r}" fill="none" stroke="#dc2626" stroke-width="20"
        stroke-dasharray="${nLen} ${c - nLen}" stroke-dashoffset="${nOff}" stroke-linecap="round" />
      <circle cx="80" cy="80" r="${r}" fill="none" stroke="#eab308" stroke-width="20"
        stroke-dasharray="${chLen} ${c - chLen}" stroke-dashoffset="${chOff}" stroke-linecap="round" />
      <circle cx="80" cy="80" r="${r}" fill="none" stroke="#ea580c" stroke-width="20"
        stroke-dasharray="${bLen} ${c - bLen}" stroke-dashoffset="${bOff}" stroke-linecap="round" />
    </svg>
    <div class="donut-center-text">
      <div class="donut-center-pct" style="color: ${centerColor};">${centerVal}</div>
      <div class="donut-center-lbl">${centerLabel}</div>
    </div>
  `;

  legend.innerHTML = `
    <div class="tissue-tile">
      <div class="tissue-swatch" style="background:#16a34a;"></div>
      <div>
        <div class="tissue-tile-title">Healthy Chlorophyll</div>
        <div class="tissue-tile-val">${healthy}%</div>
      </div>
    </div>
    <div class="tissue-tile">
      <div class="tissue-swatch" style="background:#dc2626;"></div>
      <div>
        <div class="tissue-tile-title">Necrotic Spots</div>
        <div class="tissue-tile-val" style="color:#dc2626;">${necrotic}%</div>
      </div>
    </div>
    <div class="tissue-tile">
      <div class="tissue-swatch" style="background:#eab308;"></div>
      <div>
        <div class="tissue-tile-title">Chlorosis Yellowing</div>
        <div class="tissue-tile-val" style="color:#ca8a04;">${chlorosis}%</div>
      </div>
    </div>
    <div class="tissue-tile">
      <div class="tissue-swatch" style="background:#ea580c;"></div>
      <div>
        <div class="tissue-tile-title">Water-Soaked / Blight</div>
        <div class="tissue-tile-val" style="color:#ea580c;">${blight}%</div>
      </div>
    </div>
  `;
}

// 2. Color Reflectance & Spectral Histogram
function renderSpectralHistogram(spectral) {
  const container = document.getElementById('spectralHistContainer');
  if (!container || !spectral || !spectral.bins) return;

  const width = 500;
  const height = 150;
  const padBottom = 24;
  const padLeft = 32;
  const padRight = 12;
  const plotW = width - padLeft - padRight;
  const plotH = height - padBottom - 10;

  const bins = spectral.bins;
  const numBins = bins.length;
  const binWidth = plotW / numBins;
  const barW = Math.max(3, (binWidth - 10) / 3);

  const allVals = [...(spectral.red || []), ...(spectral.green || []), ...(spectral.blue || [])];
  const maxVal = Math.max(10, Math.max(...allVals, 0));

  let barsSvg = '';
  // Grid lines
  barsSvg += `<line x1="${padLeft}" y1="10" x2="${width - padRight}" y2="10" stroke="#f1f5f9" stroke-dasharray="3" />`;
  barsSvg += `<line x1="${padLeft}" y1="${10 + plotH / 2}" x2="${width - padRight}" y2="${10 + plotH / 2}" stroke="#f1f5f9" stroke-dasharray="3" />`;
  barsSvg += `<line x1="${padLeft}" y1="${10 + plotH}" x2="${width - padRight}" y2="${10 + plotH}" stroke="#cbd5e1" stroke-width="1.5" />`;

  for (let i = 0; i < numBins; i++) {
    const xBase = padLeft + (i * binWidth) + 5;
    const rVal = (spectral.red && spectral.red[i]) || 0;
    const gVal = (spectral.green && spectral.green[i]) || 0;
    const bVal = (spectral.blue && spectral.blue[i]) || 0;

    const rH = Math.max(2, (rVal / maxVal) * plotH);
    const gH = Math.max(2, (gVal / maxVal) * plotH);
    const bH = Math.max(2, (bVal / maxVal) * plotH);

    const rY = 10 + plotH - rH;
    const gY = 10 + plotH - gH;
    const bY = 10 + plotH - bH;

    // Red bar
    barsSvg += `<rect x="${xBase}" y="${rY}" width="${barW}" height="${rH}" rx="2" fill="#ef4444" opacity="0.85"><title>Red: ${rVal}%</title></rect>`;
    // Green bar
    barsSvg += `<rect x="${xBase + barW + 1}" y="${gY}" width="${barW}" height="${gH}" rx="2" fill="#16a34a" opacity="0.9"><title>Green: ${gVal}%</title></rect>`;
    // Blue bar
    barsSvg += `<rect x="${xBase + (barW + 1) * 2}" y="${bY}" width="${barW}" height="${bH}" rx="2" fill="#3b82f6" opacity="0.85"><title>Blue: ${bVal}%</title></rect>`;

    // X-axis label
    barsSvg += `<text x="${xBase + binWidth / 2 - 4}" y="${height - 6}" font-size="9" fill="#94a3b8" text-anchor="middle" font-weight="600">${bins[i]}</text>`;
  }

  // Y-axis labels
  barsSvg += `<text x="26" y="16" font-size="9" fill="#94a3b8" text-anchor="end" font-weight="600">${Math.round(maxVal)}%</text>`;
  barsSvg += `<text x="26" y="${10 + plotH}" font-size="9" fill="#94a3b8" text-anchor="end" font-weight="600">0%</text>`;

  container.innerHTML = `
    <svg class="spectral-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
      ${barsSvg}
    </svg>
  `;
}

// 3. Infection Lifecycle & Disease Progression Stepper Diagram
function renderLifecycleDiagram(lifecycle, isHealthy) {
  const badge = document.getElementById('lifecycleStageBadge');
  const container = document.getElementById('lifecycleDiagramContainer');
  const alertBox = document.getElementById('lifecycleForecastAlert');
  if (!container || !lifecycle) return;

  const currentStage = lifecycle.current_stage || 0;

  if (badge) {
    if (isHealthy) {
      badge.textContent = '🟢 OPTIMAL CANOPY EQUILIBRIUM';
      badge.style.background = '#dcfce7';
      badge.style.color = '#15803d';
      badge.style.borderColor = '#86efac';
    } else {
      badge.textContent = `📍 ${lifecycle.stage_title.toUpperCase()}`;
      badge.style.background = '#fef2f2';
      badge.style.color = '#dc2626';
      badge.style.borderColor = '#fca5a5';
    }
  }

  const stages = lifecycle.stages || [
    { stage: 1, name: "Spore Inoculation", time: "0-48h" },
    { stage: 2, name: "Lesion & Chlorosis", time: "Day 3-6" },
    { stage: 3, name: "Necrotic Sporulation", time: "Day 7-12" },
    { stage: 4, name: "Canopy Blight", time: "> Day 12" }
  ];

  let nodesHtml = '';
  stages.forEach(st => {
    let nodeClass = '';
    let icon = st.stage;

    if (isHealthy) {
      nodeClass = 'healthy-all';
      icon = '✓';
    } else if (st.stage < currentStage) {
      nodeClass = 'passed';
      icon = '✓';
    } else if (st.stage === currentStage) {
      nodeClass = 'active';
      icon = '●';
    } else {
      nodeClass = 'upcoming';
    }

    nodesHtml += `
      <div class="lifecycle-node ${nodeClass}">
        <div class="lifecycle-circle">${icon}</div>
        <div class="lifecycle-node-name">${st.name}</div>
        <div class="lifecycle-node-time">${st.time}</div>
      </div>
    `;
  });

  container.innerHTML = nodesHtml;

  if (alertBox) {
    alertBox.innerHTML = `
      <div><strong>⚠️ Inoculum Spread Risk:</strong> <span>${lifecycle.spread_risk}</span></div>
      <div><strong>⏱️ Recommended Action Window:</strong> <span style="color:#dc2626; font-weight:800;">${lifecycle.action_urgency}</span></div>
    `;
  }
}

// 4. IPM Treatment Decision Flowchart
function renderDecisionFlowDiagram(decision, diseaseName, severity, isHealthy) {
  const container = document.getElementById('ipmDecisionTreeContainer');
  if (!container || !decision) return;

  const riskColor = isHealthy ? '#16a34a' : (decision.risk_level === 'Low' ? '#16a34a' : '#ea580c');
  const actionColor = isHealthy ? '#15803d' : '#dc2626';

  container.innerHTML = `
    <div class="ipm-step-card" style="border-top:3px solid #0288d1;">
      <div class="ipm-step-badge">1. AI Vision Target</div>
      <div class="ipm-step-title">${diseaseName}</div>
      <div class="ipm-step-desc">Threshold Area: ${decision.lesion_threshold}</div>
    </div>

    <div class="ipm-flow-arrow">➔</div>

    <div class="ipm-step-card" style="border-top:3px solid ${riskColor};">
      <div class="ipm-step-badge">2. Severity Risk</div>
      <div class="ipm-step-title" style="color:${riskColor};">${severity}</div>
      <div class="ipm-step-desc">Canopy Risk: ${decision.risk_level}</div>
    </div>

    <div class="ipm-flow-arrow">➔</div>

    <div class="ipm-step-card" style="border-top:3px solid ${actionColor};">
      <div class="ipm-step-badge" style="color:${actionColor};">3. Immediate Action</div>
      <div class="ipm-step-title" style="font-size:0.8rem;">${decision.immediate_action}</div>
      <div class="ipm-step-desc">Targeted Intervention</div>
    </div>

    <div class="ipm-flow-arrow">➔</div>

    <div class="ipm-step-card" style="border-top:3px solid #16a34a;">
      <div class="ipm-step-badge" style="color:#16a34a;">4. Agronomic Shield</div>
      <div class="ipm-step-title">${decision.pathway}</div>
      <div class="ipm-step-desc">Sanitation & Bio-barrier</div>
    </div>
  `;
}

function renderRxList(containerId, items, type) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = '';

  if (!items || items.length === 0) {
    container.innerHTML = `<div style="font-size:0.85rem; color:#64748b; padding:10px;">No specific actions required.</div>`;
    return;
  }

  items.forEach(text => {
    const item = document.createElement('div');
    item.className = `rx-item ${type}`;
    item.textContent = text;
    container.appendChild(item);
  });
}

function setRxTab(tabName) {
  const tabs = ['organic', 'chemical', 'preventive'];
  tabs.forEach(t => {
    const btn = document.getElementById(`rxTabBtn${t.charAt(0).toUpperCase() + t.slice(1)}`);
    const pane = document.getElementById(`rxPane${t.charAt(0).toUpperCase() + t.slice(1)}`);
    if (btn) btn.classList.remove('active');
    if (pane) pane.classList.remove('active');
  });

  const activeBtn = document.getElementById(`rxTabBtn${tabName.charAt(0).toUpperCase() + tabName.slice(1)}`);
  const activePane = document.getElementById(`rxPane${tabName.charAt(0).toUpperCase() + tabName.slice(1)}`);
  if (activeBtn) activeBtn.classList.add('active');
  if (activePane) activePane.classList.add('active');
}

function resetPddScan() {
  const emptyState = document.getElementById('pddEmptyState');
  const resultsContent = document.getElementById('pddResultsContent');
  if (emptyState) emptyState.style.display = 'block';
  if (resultsContent) resultsContent.style.display = 'none';
}
