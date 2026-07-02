// MediCore AI - Live Ambulance Tracking & Map Simulation

document.addEventListener("DOMContentLoaded", function () {
    const mapContainer = document.getElementById("map-leaflet");
    if (!mapContainer) return;
    
    const reqId = mapContainer.dataset.requestId;
    if (!reqId) return;
    
    // Initialize Leaflet Map
    const map = L.map('map-leaflet').setView([12.9716, 77.5946], 13);
    
    // Set OpenStreetMap Tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);
    
    // Custom Markers Icons using Font Awesome
    const patientIcon = L.divIcon({
        html: '<div style="background-color: #ef4444; color: white; width: 36px; height: 36px; border-radius: 50%; border: 3px solid white; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 10px rgba(0,0,0,0.3);"><i class="fas fa-home"></i></div>',
        className: 'custom-leaflet-icon',
        iconSize: [36, 36],
        iconAnchor: [18, 18]
    });
    
    const hospitalIcon = L.divIcon({
        html: '<div style="background-color: #1e3a8a; color: white; width: 36px; height: 36px; border-radius: 50%; border: 3px solid white; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 10px rgba(0,0,0,0.3);"><i class="fas fa-hospital"></i></div>',
        className: 'custom-leaflet-icon',
        iconSize: [36, 36],
        iconAnchor: [18, 18]
    });
    
    const ambulanceIcon = L.divIcon({
        html: '<div class="pulse-amb" style="background-color: #0d9488; color: white; width: 40px; height: 40px; border-radius: 50%; border: 3px solid white; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 15px rgba(13, 148, 136, 0.6);"><i class="fas fa-ambulance"></i></div>',
        className: 'custom-leaflet-icon',
        iconSize: [40, 40],
        iconAnchor: [20, 20]
    });
    
    let patientMarker = null;
    let hospitalMarker = null;
    let ambulanceMarker = null;
    let pathLine = null;
    
    // Polling function
    function pollTrackingData() {
        fetch(`/ambulance/api/track/${reqId}`)
            .then(res => res.json())
            .then(data => {
                if (data.status === "Waiting for assignment") {
                    document.getElementById("tracking-status").innerText = "Assigning Ambulance Driver...";
                    return;
                }
                
                updateUIState(data);
                
                const ambCoords = [data.ambulance.lat, data.ambulance.lon];
                const patCoords = [data.patient.lat, data.patient.lon];
                
                // Plot Patient
                if (!patientMarker) {
                    patientMarker = L.marker(patCoords, { icon: patientIcon }).addTo(map).bindPopup("Patient Pickup Location");
                }
                
                // Plot Hospital
                if (data.hospital.lat && !hospitalMarker) {
                    const hospCoords = [data.hospital.lat, data.hospital.lon];
                    hospitalMarker = L.marker(hospCoords, { icon: hospitalIcon }).addTo(map).bindPopup(`Destination: ${data.hospital.name}`);
                }
                
                // Plot/Move Ambulance
                if (!ambulanceMarker) {
                    ambulanceMarker = L.marker(ambCoords, { icon: ambulanceIcon }).addTo(map).bindPopup(`Ambulance: ${data.ambulance.vehicle}`);
                    
                    // Fit bounds on first render
                    const group = new L.featureGroup([patientMarker]);
                    if (hospitalMarker) group.addLayer(hospitalMarker);
                    group.addLayer(ambulanceMarker);
                    map.fitBounds(group.getBounds().pad(0.15));
                } else {
                    // Smooth transition marker move
                    ambulanceMarker.setLatLng(ambCoords);
                }
                
                // Draw route line
                if (pathLine) {
                    map.removeLayer(pathLine);
                }
                
                // Draw path line depending on status
                if (data.status === "Dispatched") {
                    pathLine = L.polyline([ambCoords, patCoords], { color: '#ef4444', weight: 4, dashArray: '8, 8' }).addTo(map);
                } else if (data.status === "Transporting" && data.hospital.lat) {
                    const hospCoords = [data.hospital.lat, data.hospital.lon];
                    pathLine = L.polyline([ambCoords, hospCoords], { color: '#3b82f6', weight: 4, dashArray: '8, 8' }).addTo(map);
                }
                
                // If Completed, stop polling
                if (data.status === "Completed") {
                    clearInterval(trackingInterval);
                    showToast("Ambulance request successfully completed.", "success");
                }
            })
            .catch(err => console.error("Tracking poll error:", err));
    }
    
    function updateUIState(data) {
        document.getElementById("tracking-status").innerText = `Status: ${data.status.toUpperCase()}`;
        document.getElementById("tracking-eta").innerText = `${data.eta} Mins`;
        
        const badge = document.getElementById("status-badge");
        if (badge) {
            badge.className = `badge-status`;
            if (data.status === "Dispatched") badge.classList.add("badge-pending");
            else if (data.status === "Transporting") badge.classList.add("badge-confirmed");
            else if (data.status === "Completed") badge.classList.add("badge-completed");
            else badge.classList.add("badge-cancelled");
            badge.innerText = data.status;
        }
        
        document.getElementById("driver-name").innerText = data.ambulance.driver;
        document.getElementById("driver-phone").innerText = data.ambulance.phone;
        document.getElementById("vehicle-number").innerText = data.ambulance.vehicle;
    }
    
    // Trigger initial load and set interval
    pollTrackingData();
    const trackingInterval = setInterval(pollTrackingData, 3000);
});
