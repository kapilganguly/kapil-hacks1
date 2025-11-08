// --- Map Initialization ---
// Center the map on Bangalore
const map = L.map('map').setView([12.9716, 77.5946], 12);

// Add the "tile layer" - this is the map background from OpenStreetMap
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

// --- Global State ---
// This object will store our Leaflet marker objects, keyed by trip_id.
// This allows us to find and move markers instead of redrawing them. [32]
let ambulanceMarkers = {};

const statusRow = document.getElementById('status-row');

/**
 * The main update function.
 * This will be called every 2 seconds by setInterval.
 */
async function updateDashboard() {
    try {
        const response = await fetch('/api/live-feed');
        if (!response.ok) {
            console.error("Error fetching live feed.");
            return;
        }
        
        const activeTrips = await response.json(); // This is a LIST of trip objects [22]
        
        // --- 1. Update the Status Metrics ---
        updateMetrics(activeTrips);

        // --- 2. Update the Map Markers ---
        updateMapMarkers(activeTrips);

    } catch (error) {
        console.error("Dashboard update error:", error);
    }
}

/**
 * Updates the info boxes at the top of the dashboard.
 */
function updateMetrics(activeTrips) {
    statusRow.innerHTML = ""; // Clear old metrics
    
    if (activeTrips.length === 0) {
        statusRow.innerHTML = `
            <div class="col-12">
                <div class_name="info-box" style="background-color: #28a745; color: #fff;">
                    <div class="info-box-content p-3">
                        <span class="info-box-text fs-4">System Status</span>
                        <span class="info-box-number fs-3">ALL CLEAR</span>
                    </div>
                </div>
            </div>`;
        return;
    }
    
    // Create a new info box for each active trip
    activeTrips.forEach(trip => {
        const elapsed = Math.floor(Date.now() / 1000) - trip.start_time;
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;

        const metricHtml = `
            <div class="col-md-4">
                <div class="info-box alert-critical">
                    <span class="info-box-icon"><i class="fas fa-ambulance"></i></span>
                    <div class="info-box-content">
                        <span class="info-box-text">ACTIVE ALERT: ${trip.driver_id}</span>
                        <span class="info-box-number">Patient: ${trip.patient_status}</span>
                        <small>To: ${trip.destination}</small><br>
                        <small>Time Elapsed: ${minutes}m ${seconds}s</small>
                    </div>
                </div>
            </div>`;
        statusRow.innerHTML += metricHtml;
    });
}

/**
 * This is the core "add/update/remove" logic for the map markers.
 */
function updateMapMarkers(activeTrips) {
    // We need to keep track of which trips are still active
    const activeTripIds = new Set();

    // Loop 1: Add new markers and update existing ones [32]
    activeTrips.forEach(trip => {
        const tripId = trip.trip_id;
        activeTripIds.add(tripId);
        
        const newPos = [trip.latitude, trip.longitude];
        
        if (ambulanceMarkers.hasOwnProperty(tripId)) {
            // CASE 1: Marker already exists. Just move it.
            ambulanceMarkers[tripId].setLatLng(newPos); // [32]
        } else {
            // CASE 2: New trip. Create a new marker.
            const newMarker = L.marker(newPos, {
                // We will add custom icons in the "Edge Cases" section
            }).addTo(map);
            
            newMarker.bindPopup(`
                <b>Ambulance:</b> ${trip.driver_id}<br>
                <b>Patient:</b> ${trip.patient_status}<br>
                <b>To:</b> ${trip.destination}
            `);
            
            // Store the new marker for future updates
            ambulanceMarkers[tripId] = newMarker; // [32]
        }
    });

    // Loop 2: Remove any markers for trips that have ended
    Object.keys(ambulanceMarkers).forEach(existingTripId => {
        if (!activeTripIds.has(existingTripId)) {
            // CASE 3: This trip is no longer in the active list. Remove it.
            map.removeLayer(ambulanceMarkers);
            delete trips[tripId];

        }
    });
}


// --- Start the dashboard ---
console.log("Starting Green Corridor dashboard...");
// Run the update function immediately, then start the 2-second loop.
updateDashboard(); 
setInterval(updateDashboard, 2000); // This is the non-blocking replacement for `time.sleep(2)` [33, 34, 35]
