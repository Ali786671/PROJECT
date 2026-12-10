import re

app_js_path = r"frontend/js/app.js"

with open(app_js_path, "r", encoding="utf-8") as f:
    content = f.read()

# Locate from `// Location & Weather Auto-Detect` down to `async function handlePredict(e) {`
target_start = "// Location & Weather Auto-Detect"
target_end = "// Core Prediction Handler\nasync function handlePredict(e) {"

start_idx = content.find(target_start)
end_idx = content.find(target_end)

if start_idx == -1 or end_idx == -1:
    print(f"Error: target strings not found (start_idx={start_idx}, end_idx={end_idx})")
    exit(1)

replacement = """// Location & Weather Auto-Detect
function parseCoordsInput(query) {
  if (!query || typeof query !== 'string') return null;
  const trimmed = query.trim();
  const regex = /^\\s*([+-]?\\d+(?:\\.\\d+)?)\\s*°?\\s*([NSns])?[,\\s/]+\\s*([+-]?\\d+(?:\\.\\d+)?)\\s*°?\\s*([EWew])?\\s*$/;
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

"""

new_content = content[:start_idx] + replacement + content[end_idx:]

with open(app_js_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print(f"Successfully patched {app_js_path}. New size: {len(new_content)} bytes.")
