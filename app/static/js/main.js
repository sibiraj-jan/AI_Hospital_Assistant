// MediCore AI - Core Application Script

document.addEventListener("DOMContentLoaded", function () {
    // 1. Theme Toggle System
    const body = document.body;
    const themeBtn = document.getElementById("theme-toggle");
    
    // Check local storage for preference
    const savedTheme = localStorage.getItem("theme") || "light";
    if (savedTheme === "dark") {
        body.classList.add("dark-mode");
        if (themeBtn) themeBtn.innerHTML = '<i class="fas fa-sun"></i>';
    } else {
        body.classList.remove("dark-mode");
        if (themeBtn) themeBtn.innerHTML = '<i class="fas fa-moon"></i>';
    }
    
    if (themeBtn) {
        themeBtn.addEventListener("click", function () {
            body.classList.toggle("dark-mode");
            const isDark = body.classList.contains("dark-mode");
            localStorage.setItem("theme", isDark ? "dark" : "light");
            themeBtn.innerHTML = isDark ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
            showToast(`Theme switched to ${isDark ? 'Dark' : 'Light'} Mode`, "info");
        });
    }

    // 2. Global SOS Alert Trigger Handler
    const sosButtons = document.querySelectorAll(".trigger-sos-btn");
    sosButtons.forEach(btn => {
        btn.addEventListener("click", function () {
            triggerSOS();
        });
    });
});

// Toast Notification System
function showToast(message, type = "success") {
    // Check if container exists, else create it
    let container = document.getElementById("toast-container");
    if (!container) {
        container = document.createElement("div");
        container.id = "toast-container";
        container.style.position = "fixed";
        container.style.top = "20px";
        container.style.right = "20px";
        container.style.zIndex = "9999";
        container.style.display = "flex";
        container.style.flexDirection = "column";
        container.style.gap = "10px";
        document.body.appendChild(container);
    }
    
    const toast = document.createElement("div");
    toast.className = `glass-card p-3 d-flex align-items-center gap-3 border-start border-4`;
    
    // Color map based on type
    const colors = {
        success: "#10b981",
        danger: "#ef4444",
        warning: "#f59e0b",
        info: "#3b82f6"
    };
    
    toast.style.borderLeftColor = colors[type] || colors.success;
    toast.style.minWidth = "280px";
    toast.style.transform = "translateX(120%)";
    toast.style.transition = "transform 0.4s cubic-bezier(0.4, 0, 0.2, 1)";
    toast.style.backgroundColor = "var(--sidebar-bg)";
    
    const icon = {
        success: "fa-check-circle text-success",
        danger: "fa-exclamation-triangle text-danger",
        warning: "fa-exclamation-circle text-warning",
        info: "fa-info-circle text-info"
    }[type] || "fa-bell text-primary";
    
    toast.innerHTML = `
        <i class="fas ${icon} fa-lg"></i>
        <div style="flex-grow:1; font-size:0.9rem; font-weight:500;">${message}</div>
        <button type="button" class="btn-close" style="font-size:0.75rem;" onclick="this.parentElement.remove()"></button>
    `;
    
    container.appendChild(toast);
    
    // Animate in
    setTimeout(() => {
        toast.style.transform = "translateX(0)";
    }, 50);
    
    // Auto remove
    setTimeout(() => {
        toast.style.transform = "translateX(120%)";
        setTimeout(() => {
            toast.remove();
        }, 400);
    }, 4500);
}

// Global SOS algorithm
function triggerSOS() {
    showToast("SOS Triggered. Acquiring GPS location...", "warning");
    
    // Check for navigator geolocation support
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                sendSOSRequest(position.coords.latitude, position.coords.longitude);
            },
            (error) => {
                console.error("GPS access denied, utilizing fallback coords.", error);
                // Send default city center coordinates
                sendSOSRequest(12.9716, 77.5946, "Geocoding fallback address");
            },
            { enableHighAccuracy: true, timeout: 8000 }
        );
    } else {
        showToast("Geolocation not supported by browser. Sending default coords.", "warning");
        sendSOSRequest(12.9716, 77.5946, "Browser fallback location");
    }
}

function sendSOSRequest(lat, lon, address = "Emergency Location Coordinates Captured") {
    const formData = new FormData();
    formData.append("latitude", lat);
    formData.append("longitude", lon);
    formData.append("address", address);
    
    fetch("/ambulance/sos", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === "success") {
            showToast("🚨 EMERGENCY DISPATCH ACTIVATED!", "danger");
            // Redirect to tracking page
            setTimeout(() => {
                window.location.href = `/ambulance/track/${data.request_id}`;
            }, 1500);
        } else {
            showToast("Failed to dispatch SOS. Please call support desk.", "danger");
        }
    })
    .catch(err => {
        console.error(err);
        showToast("Network failure dispatching SOS alert.", "danger");
    });
}
