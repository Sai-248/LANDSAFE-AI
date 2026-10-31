// Initialize Leaflet Map
const map = L.map('map').setView([20.5937, 78.9629], 5);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© OpenStreetMap contributors | LANDSAFE-AI'
}).addTo(map);

setTimeout(() => { map.invalidateSize(); }, 200);

let currentMarker = null;

// Helper 1: Geocoding Location
async function geocodeLocation(query) {
    try {
        const response = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}`);
        const data = await response.json();
        if (data && data.length > 0) {
            return {
                lat: parseFloat(data[0].lat),
                lng: parseFloat(data[0].lon),
                displayName: data[0].display_name
            };
        }
    } catch (e) {
        console.error("Geocode error:", e);
    }
    return null;
}

// Helper 2: Sliders Auto Update
function updateSliderField(sliderId, labelId, value) {
    const slider = document.getElementById(sliderId);
    const label = document.getElementById(labelId);
    if (slider) slider.value = value;
    if (label) label.innerText = value;
}

// Helper 3: Dropdowns Auto Update & Sync
function updateDropdownField(selectId, targetValue) {
    const select = document.getElementById(selectId);
    if (!select || !targetValue) return;

    let matchFound = false;
    for (let i = 0; i < select.options.length; i++) {
        const option = select.options[i];
        if (option.value.trim().toLowerCase() === targetValue.trim().toLowerCase() ||
            option.text.trim().toLowerCase() === targetValue.trim().toLowerCase()) {
            select.selectedIndex = i;
            matchFound = true;
            break;
        }
    }

    if (!matchFound) {
        const newOpt = new Option(targetValue, targetValue, true, true);
        select.add(newOpt);
        select.value = targetValue;
    }
}

// Predict Button Trigger Event
const predictBtn = document.getElementById('predictBtn');
if (predictBtn) {
    predictBtn.addEventListener('click', async () => {
        const locationInput = document.getElementById('locationInput');
        const resBox = document.getElementById('resultBox');

        if (!locationInput || !locationInput.value.trim()) {
            resBox.innerHTML = `<h3 style="color:#f85149;">⚠️ Please enter a location name!</h3>`;
            return;
        }

        const locationText = locationInput.value.trim();
        resBox.innerHTML = '<h3>Fetching Live Location Data & Assessing Risk...</h3>';

        const locData = await geocodeLocation(locationText);

        if (!locData) {
            resBox.className = "result-card critical";
            resBox.innerHTML = `<h3 style="color: #f85149;">❌ Invalid Location: "${locationText}"</h3>`;
            return;
        }

        const placeName = locData.displayName.split(',')[0];

        try {
            const response = await fetch('/predict_auto', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    lat: locData.lat,
                    lng: locData.lng,
                    place_name: placeName
                })
            });

            const data = await response.json();

            // 1. Sliders Auto Sync
            updateSliderField('rainSlider', 'rainVal', data.rain_24h);
            updateSliderField('cumRainSlider', 'cumRainVal', data.rain_3day);
            updateSliderField('slopeSlider', 'slopeVal', data.slope);
            updateSliderField('eleSlider', 'eleVal', data.elevation);
            updateSliderField('pastSlider', 'pastVal', data.past_incidents);

            // 2. Dropdowns Auto Sync (Left Sidebar = Right Card)
            updateDropdownField('soilProfile', data.soil_profile);
            updateDropdownField('landCover', data.land_cover);

            if (currentMarker) map.removeLayer(currentMarker);

            let pulseClass = "beacon-pulse-green";
            let statusTag = "✅ SAFE / LOW RISK ZONE";

            if (data.risk_level === "Critical" || data.risk_level === "High") {
                pulseClass = "beacon-pulse-red";
                statusTag = data.risk_level === "Critical" ? "🚨 CRITICAL LANDSLIDE WARNING" : "⚠️ HIGH LANDSLIDE HAZARD";
            } else if (data.risk_level === "Moderate") {
                pulseClass = "beacon-pulse-yellow";
                statusTag = "⚡ MODERATE RISK";
            }

            const customIcon = L.divIcon({
                className: pulseClass,
                html: '<div class="beacon-core"></div>',
                iconSize: [22, 22],
                iconAnchor: [11, 11],
                popupAnchor: [0, -11]
            });

            map.flyTo([locData.lat, locData.lng], 11, { duration: 1.5 });

            currentMarker = L.marker([locData.lat, locData.lng], { icon: customIcon })
                .addTo(map)
                .bindPopup(`<b>${placeName}</b><br>Status: ${statusTag}<br>Risk Score: ${data.risk_score}`)
                .openPopup();

            resBox.className = `result-card ${data.risk_level.toLowerCase()}`;
            resBox.innerHTML = `
                <h3>Region: <b style="color: #58a6ff;">${placeName}</b> | Status: <b>${data.risk_level}</b> (Score: ${data.risk_score})</h3>
                <p style="margin-top: 8px;"><b>Auto-Evaluated Parameters:</b></p>
                <ul style="margin-left: 20px; margin-top: 4px; color: #c9d1d9;">
                    <li>Live 24h Rainfall: <b>${data.rain_24h} mm</b></li>
                    <li>Terrain Elevation: <b>${data.elevation} m</b></li>
                    <li>Terrain Slope: <b>${data.slope}°</b></li>
                    <li>Soil Profile: <b>${data.soil_profile}</b></li>
                    <li>Land Cover: <b>${data.land_cover}</b></li>
                </ul>
            `;
        } catch (err) {
            console.error(err);
            resBox.innerHTML = `<h3 style="color:#f85149;">Error processing prediction request.</h3>`;
        }
    });
}