// MediCore AI - Dashboard Analytics and Charts

document.addEventListener("DOMContentLoaded", function () {
    const statsContainer = document.getElementById("analytics-dashboard-flag");
    if (!statsContainer) return; // Only load on dashboards that have charts
    
    // Fetch stats data
    fetch("/dashboard/api/stats")
        .then(res => res.json())
        .then(data => {
            initializeCharts(data);
        })
        .catch(err => console.error("Error loading dashboard metrics:", err));
});

function initializeCharts(data) {
    const isDark = document.body.classList.contains("dark-mode");
    const textColor = isDark ? "#94a3b8" : "#64748b";
    const gridColor = isDark ? "rgba(255, 255, 255, 0.08)" : "rgba(0, 0, 0, 0.05)";

    // Common options
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                labels: {
                    color: textColor,
                    font: { family: 'Outfit' }
                }
            }
        }
    };

    // 1. Disease Analytics Chart (Doughnut)
    const ctxDisease = document.getElementById("diseaseChart");
    if (ctxDisease) {
        new Chart(ctxDisease, {
            type: 'doughnut',
            data: {
                labels: data.disease_analytics.labels,
                datasets: [{
                    data: data.disease_analytics.values,
                    backgroundColor: [
                        '#0d9488', '#2563eb', '#f59e0b', '#ef4444', 
                        '#7c3aed', '#db2777', '#16a34a', '#4b5563'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                ...commonOptions,
                cutout: '65%'
            }
        });
    }

    // 2. Appointment Statistics (Bar Chart)
    const ctxAppt = document.getElementById("appointmentChart");
    if (ctxAppt) {
        new Chart(ctxAppt, {
            type: 'bar',
            data: {
                labels: data.appointment_stats.labels,
                datasets: [{
                    label: 'Appointments Count',
                    data: data.appointment_stats.values,
                    backgroundColor: ['#f59e0b', '#3b82f6', '#ef4444', '#10b981'],
                    borderRadius: 8
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: textColor }
                    },
                    y: {
                        grid: { color: gridColor },
                        ticks: { color: textColor, stepSize: 1 }
                    }
                }
            }
        });
    }

    // 3. Monthly Patients (Line Chart)
    const ctxPatients = document.getElementById("patientsChart");
    if (ctxPatients) {
        new Chart(ctxPatients, {
            type: 'line',
            data: {
                labels: data.monthly_patients.labels,
                datasets: [{
                    label: 'New Patients Enrolled',
                    data: data.monthly_patients.values,
                    borderColor: '#0d9488',
                    backgroundColor: 'rgba(13, 148, 136, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: textColor }
                    },
                    y: {
                        grid: { color: gridColor },
                        ticks: { color: textColor }
                    }
                }
            }
        });
    }

    // 4. Revenue Graph (Line Chart)
    const ctxRevenue = document.getElementById("revenueChart");
    if (ctxRevenue) {
        new Chart(ctxRevenue, {
            type: 'line',
            data: {
                labels: data.revenue_growth.labels,
                datasets: [{
                    label: 'Revenue (₹)',
                    data: data.revenue_growth.values,
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 255, 0.1)',
                    fill: true,
                    tension: 0.3,
                    borderWidth: 3
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: textColor }
                    },
                    y: {
                        grid: { color: gridColor },
                        ticks: { color: textColor }
                    }
                }
            }
        });
    }

    // 5. Ambulance Requests (Doughnut)
    const ctxAmb = document.getElementById("ambulanceChart");
    if (ctxAmb) {
        new Chart(ctxAmb, {
            type: 'doughnut',
            data: {
                labels: data.ambulance_requests.labels,
                datasets: [{
                    data: data.ambulance_requests.values,
                    backgroundColor: ['#f59e0b', '#3b82f6', '#ec4899', '#10b981'],
                    borderWidth: 0
                }]
            },
            options: {
                ...commonOptions,
                cutout: '60%'
            }
        });
    }

    // 6. AI prediction severity counts (Horizontal Bar)
    const ctxSeverity = document.getElementById("severityChart");
    if (ctxSeverity) {
        new Chart(ctxSeverity, {
            type: 'bar',
            data: {
                labels: data.ai_severity.labels,
                datasets: [{
                    label: 'Cases Analyzed',
                    data: data.ai_severity.values,
                    backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                    borderRadius: 6
                }]
            },
            options: {
                ...commonOptions,
                indexAxis: 'y',
                scales: {
                    x: {
                        grid: { color: gridColor },
                        ticks: { color: textColor, stepSize: 1 }
                    },
                    y: {
                        grid: { display: false },
                        ticks: { color: textColor }
                    }
                }
            }
        });
    }
}
