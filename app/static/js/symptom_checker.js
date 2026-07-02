// MediCore AI - Symptom Checker Module

document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("symptom-form");
    const resultsContainer = document.getElementById("diagnosis-results");
    
    if (!form) return;
    
    form.addEventListener("submit", function (e) {
        e.preventDefault();
        
        // 1. Extract checked symptoms
        const checkedBoxes = document.querySelectorAll("input[name='symptoms']:checked");
        if (checkedBoxes.length === 0) {
            showToast("Please check at least one symptom before analyzing.", "warning");
            return;
        }
        
        const symptomsList = Array.from(checkedBoxes).map(cb => cb.value);
        
        // Show loading spinner
        resultsContainer.innerHTML = `
            <div class="glass-card p-5 text-center mt-4">
                <div class="spinner-border text-teal mb-3" style="color: var(--brand-teal);" role="status"></div>
                <h5 class="fw-semibold">MediCore AI is computing diagnostics...</h5>
                <p class="text-secondary small mb-0">Running neural features mapping and severity analytics.</p>
            </div>
        `;
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
        
        // Call API
        fetch("/ai/api/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ symptoms: symptomsList })
        })
        .then(res => res.json())
        .then(data => {
            if (data.error) {
                resultsContainer.innerHTML = `<div class="alert alert-danger mt-4">${data.error}</div>`;
                return;
            }
            
            renderDiagnosis(data);
        })
        .catch(err => {
            console.error(err);
            resultsContainer.innerHTML = `
                <div class="alert alert-danger mt-4">
                    Network error occurred during AI analysis. Please check connection and try again.
                </div>
            `;
        });
    });
});

function renderDiagnosis(data) {
    const resultsContainer = document.getElementById("diagnosis-results");
    
    // Severity styling parameters
    const badgeColors = {
        Low: "badge-completed",
        Medium: "badge-pending",
        High: "badge-cancelled"
    };
    
    const severityBadge = `<span class="badge-status ${badgeColors[data.severity]}">${data.severity} Risk</span>`;
    const confidencePct = `${(data.confidence * 100).toFixed(1)}%`;
    
    // Generate markup
    let html = `
        <div class="glass-card p-4 mt-4 border-start border-4 border-teal animate__animated animate__fadeIn">
            <div class="d-flex justify-content-between align-items-start mb-3 flex-wrap gap-2">
                <div>
                    <h4 class="fw-bold mb-1 text-teal" style="color: var(--brand-teal);">${data.disease}</h4>
                    <p class="text-secondary small mb-0">Diagnostic Confidence: <strong class="text-primary">${confidencePct}</strong></p>
                </div>
                <div>
                    ${severityBadge}
                </div>
            </div>
            
            <div class="row g-4 mt-2">
                <div class="col-md-6">
                    <div class="p-3 rounded bg-hover" style="background-color: var(--hover-bg);">
                        <h6 class="fw-bold text-blue mb-2"><i class="fas fa-hospital-user me-2"></i>Recommended Department</h6>
                        <p class="mb-0 fw-semibold text-primary">${data.department}</p>
                        <small class="text-secondary">Please book an appointment with our specialist in this wing.</small>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="p-3 rounded bg-hover" style="background-color: var(--hover-bg);">
                        <h6 class="fw-bold text-amber mb-2"><i class="fas fa-pills me-2"></i>Suggested Medicines</h6>
                        <p class="mb-0 fw-semibold text-primary">${data.medicines}</p>
                        <small class="text-secondary">Consult a physician before self-medicating.</small>
                    </div>
                </div>
            </div>
            
            <div class="mt-4 p-3 rounded" style="background-color: var(--hover-bg); border-left: 4px solid var(--brand-blue);">
                <h6 class="fw-bold text-primary"><i class="fas fa-info-circle me-2"></i>Lifestyle Care Advice</h6>
                <p class="mb-0 text-secondary" style="font-size:0.95rem;">${data.advice}</p>
            </div>
            
            <div class="d-flex gap-3 mt-4 flex-wrap">
                <a href="/appointments/book" class="btn btn-teal px-4" style="background-color: var(--brand-teal); border:none; color:white; border-radius:8px;">
                    <i class="fas fa-calendar-check me-2"></i>Book Specialist Consultation
                </a>
    `;
    
    // Add PDF export button if prediction logged to DB
    if (data.log_id) {
        html += `
            <a href="/ai/api/diagnosis/${data.log_id}/export-pdf" class="btn btn-outline-secondary px-4" style="border-radius:8px;">
                <i class="fas fa-file-pdf me-2"></i>Download PDF Report
            </a>
        `;
    }
    
    html += `
            </div>
        </div>
    `;
    
    resultsContainer.innerHTML = html;
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
}
