// This script runs on both /ticket and /trip pages
document.addEventListener("DOMContentLoaded", () => {
    
    // --- Logic for Logout Button (present on both pages) ---
    const logoutBtn = document.getElementById("logout-button");
    if (logoutBtn) {
        logoutBtn.addEventListener("click", async () => {
            await fetch('/api/logout', { method: 'POST' });
            window.location.href = '/';
        });
    }

    // --- Logic for ticket.html (Raise Ticket) ---
    const ticketForm = document.getElementById("ticket-form");
    if (ticketForm) {
        ticketForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const startLocation = ROUTE_DATA; // Get first point from route
            const data = {
                patient_status: document.getElementById("patient-status").value,
                destination: document.getElementById("destination").value,
                start_lat: startLocation.lat,
                start_lon: startLocation.lon
            };

            try {
                const response = await fetch('/api/trip/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                if (result.success) {
                    // Save the new trip_id in the browser's session storage
                    // This allows us to "pass" it to the next page
                    sessionStorage.setItem('current_trip_id', result.trip_id);
                    sessionStorage.setItem('current_route_index', 0);
                    
                    // Redirect to the trip-in-progress page
                    window.location.href = '/trip';
                } else {
                    document.getElementById("alert-placeholder").textContent = result.error |

| "Failed to start trip.";
                }
            } catch (error) {
                console.error("Error starting trip:", error);
            }
        });
    }

    // --- Logic for trip.html (Trip in Progress) ---
    const moveButton = document.getElementById("move-button");
    const endButton = document.getElementById("end-button");
    const statusLabel = document.getElementById("route-status");

    if (moveButton) { // If we are on the trip.html page
        let tripId = sessionStorage.getItem('current_trip_id');
        let routeIndex = parseInt(sessionStorage.getItem('current_route_index') |

| 0);
        
        const updateStatusLabel = () => {
            statusLabel.textContent = `At Point ${routeIndex + 1} of ${ROUTE_DATA.length}.`;
        };
        updateStatusLabel(); // Set initial label

        moveButton.addEventListener("click", async () => {
            if (routeIndex >= ROUTE_DATA.length - 1) {
                alert("You have already arrived at the destination!");
                return;
            }

            // Move to the next point
            routeIndex++;
            const nextLocation = ROUTE_DATA[routeIndex];
            
            const data = {
                trip_id: tripId,
                latitude: nextLocation.lat,
                longitude: nextLocation.lon
            };

            try {
                // Send the update to the API [27]
                const response = await fetch('/api/trip/update', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                
                if (response.ok) {
                    // Update our session storage and UI
                    sessionStorage.setItem('current_route_index', routeIndex);
                    updateStatusLabel();
                    if (routeIndex === ROUTE_DATA.length - 1) {
                         statusLabel.textContent = "Arrived at destination!";
                         moveButton.disabled = true;
                    }
                } else {
                    alert("Failed to update location. Check connection.");
                }
            } catch (error) {
                console.error("Error updating location:", error);
            }
        });

        endButton.addEventListener("click", async () => {
            if (!confirm("Are you sure you want to end the trip?")) {
                return;
            }

            try {
                const response = await fetch('/api/trip/end', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ trip_id: tripId })
                });

                if (response.ok) {
                    // Clear session and redirect to the ticket page
                    sessionStorage.removeItem('current_trip_id');
                    sessionStorage.removeItem('current_route_index');
                    window.location.href = '/ticket';
                } else {
                    alert("Failed to end trip.");
                }
            } catch (error) {
                console.error("Error ending trip:", error);
            }
        });
    }
});