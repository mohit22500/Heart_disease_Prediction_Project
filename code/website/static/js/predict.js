/**
 * HeartGuard AI — Multi-Step Prediction Form JavaScript
 * Handles step navigation, validation, and form submission
 */

document.addEventListener('DOMContentLoaded', () => {
    let currentStep = 1;
    const totalSteps = 4;

    const steps = document.querySelectorAll('.form-step');
    const progressSteps = document.querySelectorAll('.progress-step');
    const stepLines = document.querySelectorAll('.step-line');

    // ── Navigation: Next ────────────────────────────────────────────────────
    document.querySelectorAll('.next-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            if (validateStep(currentStep)) {
                goToStep(currentStep + 1);
            }
        });
    });

    // ── Navigation: Previous ────────────────────────────────────────────────
    document.querySelectorAll('.prev-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            goToStep(currentStep - 1);
        });
    });

    // ── Go to step ──────────────────────────────────────────────────────────
    function goToStep(step) {
        if (step < 1 || step > totalSteps) return;

        // Hide current step
        steps.forEach(s => s.classList.remove('active'));

        // Show target step
        document.querySelector(`.form-step[data-step="${step}"]`).classList.add('active');

        // Update progress bar
        progressSteps.forEach((ps, i) => {
            const stepNum = i + 1;
            ps.classList.remove('active', 'completed');
            if (stepNum === step) {
                ps.classList.add('active');
            } else if (stepNum < step) {
                ps.classList.add('completed');
            }
        });

        // Update step lines
        stepLines.forEach((line, i) => {
            if (i < step - 1) {
                line.classList.add('active');
            } else {
                line.classList.remove('active');
            }
        });

        currentStep = step;

        // Scroll to top of form
        window.scrollTo({ top: 100, behavior: 'smooth' });
    }

    // ── Step Validation ─────────────────────────────────────────────────────
    function validateStep(step) {
        const stepEl = document.querySelector(`.form-step[data-step="${step}"]`);
        const inputs = stepEl.querySelectorAll('input, select');
        let valid = true;

        inputs.forEach(input => {
            if (!input.checkValidity()) {
                input.style.borderColor = 'var(--accent-coral)';
                valid = false;
                setTimeout(() => {
                    input.style.borderColor = '';
                }, 2000);
            }
        });

        if (!valid) {
            showToast('Please fill in all fields correctly.', 'error');
        }

        return valid;
    }

    // ── Form Submission ─────────────────────────────────────────────────────
    const form = document.getElementById('predictForm');
    const loading = document.getElementById('loadingOverlay');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!validateStep(currentStep)) return;

        // Collect all form data
        const formData = {
            age: parseInt(document.getElementById('age').value),
            sex: parseInt(document.getElementById('sex').value),
            cp: parseInt(document.getElementById('cp').value),
            trestbps: parseInt(document.getElementById('trestbps').value),
            chol: parseInt(document.getElementById('chol').value),
            fbs: parseInt(document.getElementById('fbs').value),
            restecg: parseInt(document.getElementById('restecg').value),
            thalach: parseInt(document.getElementById('thalach').value),
            exang: parseInt(document.getElementById('exang').value),
            oldpeak: parseFloat(document.getElementById('oldpeak').value),
            slope: parseInt(document.getElementById('slope').value),
            ca: parseInt(document.getElementById('ca').value),
            thal: parseInt(document.getElementById('thal').value)
        };

        // Show loading
        loading.style.display = 'flex';

        try {
            const { ok, data } = await apiRequest('/api/predict', 'POST', formData);

            if (ok) {
                // Store results in sessionStorage for the results page
                sessionStorage.setItem('predictionResult', JSON.stringify(data));
                
                // Small delay for the loading animation effect
                setTimeout(() => {
                    window.location.href = '/results';
                }, 1500);
            } else {
                loading.style.display = 'none';
                showToast(data.error || 'Prediction failed. Please try again.', 'error');
            }
        } catch (err) {
            loading.style.display = 'none';
            showToast('Connection error. Please try again.', 'error');
        }
    });
});
