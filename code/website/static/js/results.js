/**
 * HeartGuard AI — Results Page JavaScript
 * Handles animated gauge, risk factor display, and recommendations
 */

document.addEventListener('DOMContentLoaded', () => {
    const result = sessionStorage.getItem('predictionResult');

    if (!result) {
        // No results found — show loading/empty state
        return;
    }

    const data = JSON.parse(result);
    const loading = document.getElementById('resultsLoading');
    const content = document.getElementById('resultsContent');

    // Hide loading, show content
    loading.style.display = 'none';
    content.style.display = 'block';

    // ── Animated Gauge ──────────────────────────────────────────────────────
    const riskPercent = data.risk_percentage;
    const gaugeValue = document.getElementById('gaugeValue');
    const gaugeCircle = document.getElementById('gaugeCircle');

    // Determine color based on risk
    let gaugeColor;
    if (riskPercent < 30) {
        gaugeColor = '#22c55e'; // green
    } else if (riskPercent < 60) {
        gaugeColor = '#f59e0b'; // amber
    } else {
        gaugeColor = '#ff4757'; // red
    }

    // Animate the gauge
    let currentPercent = 0;
    const targetDegrees = (riskPercent / 100) * 360;

    const gaugeAnimation = setInterval(() => {
        currentPercent += 1;
        if (currentPercent > riskPercent) {
            currentPercent = riskPercent;
            clearInterval(gaugeAnimation);
        }

        const degrees = (currentPercent / 100) * 360;
        gaugeCircle.style.background = `conic-gradient(
            ${gaugeColor} 0deg,
            ${gaugeColor} ${degrees}deg,
            rgba(255, 255, 255, 0.05) ${degrees}deg
        )`;
        gaugeValue.textContent = `${Math.round(currentPercent)}%`;
        gaugeValue.style.color = gaugeColor;
    }, 20);

    // ── Result Card ─────────────────────────────────────────────────────────
    const resultCard = document.getElementById('resultCard');
    const resultBadge = document.getElementById('resultBadge');
    const resultIcon = document.getElementById('resultIcon');
    const resultLabel = document.getElementById('resultLabel');
    const confidenceValue = document.getElementById('confidenceValue');

    const isPositive = data.prediction === 1;

    if (isPositive) {
        resultCard.classList.add('positive');
        resultBadge.classList.add('positive');
        resultIcon.textContent = '⚠️';
        resultLabel.textContent = 'Heart Disease Risk Detected';
    } else {
        resultCard.classList.add('negative');
        resultBadge.classList.add('negative');
        resultIcon.textContent = '✅';
        resultLabel.textContent = 'No Heart Disease Risk Detected';
    }

    confidenceValue.textContent = `${data.confidence}%`;

    // ── Risk Factors ────────────────────────────────────────────────────────
    const riskGrid = document.getElementById('riskGrid');

    if (data.risk_factors && data.risk_factors.length > 0) {
        data.risk_factors.forEach(factor => {
            const item = document.createElement('div');
            item.className = 'risk-item';
            item.innerHTML = `
                <div class="risk-dot ${factor.status}"></div>
                <div class="risk-info">
                    <h4>${factor.feature}: ${factor.value} ${factor.unit}</h4>
                    <p>${factor.message}</p>
                </div>
            `;
            riskGrid.appendChild(item);
        });
    }

    // ── Recommendations ─────────────────────────────────────────────────────
    const recList = document.getElementById('recList');
    const recommendations = getRecommendations(data);

    recommendations.forEach(rec => {
        const li = document.createElement('li');
        li.innerHTML = `
            <span class="rec-icon">${rec.icon}</span>
            <span>${rec.text}</span>
        `;
        recList.appendChild(li);
    });
});


/**
 * Generate health recommendations based on prediction results and input data
 */
function getRecommendations(data) {
    const recs = [];
    const input = data.input_data;
    const isPositive = data.prediction === 1;

    // Always recommend
    recs.push({
        icon: '👨‍⚕️',
        text: 'Consult with a qualified healthcare provider for a comprehensive evaluation. This AI assessment is not a substitute for professional medical advice.'
    });

    if (isPositive) {
        recs.push({
            icon: '🏥',
            text: 'Based on the prediction, we recommend scheduling a comprehensive cardiac examination with your doctor as soon as possible.'
        });
    }

    // Blood pressure
    if (input.trestbps && parseInt(input.trestbps) > 130) {
        recs.push({
            icon: '💊',
            text: `Your resting blood pressure (${input.trestbps} mm Hg) is elevated. Consider reducing sodium intake, managing stress, and discussing blood pressure management with your doctor.`
        });
    }

    // Cholesterol
    if (input.chol && parseInt(input.chol) > 240) {
        recs.push({
            icon: '🥗',
            text: `Your cholesterol level (${input.chol} mg/dl) is high. Focus on a heart-healthy diet rich in fruits, vegetables, whole grains, and lean proteins. Limit saturated fats.`
        });
    }

    // Heart rate
    if (input.thalach && parseInt(input.thalach) < 120) {
        recs.push({
            icon: '🏃',
            text: `Your maximum heart rate (${input.thalach} bpm) is below the typical range. Regular aerobic exercise can help improve cardiovascular fitness.`
        });
    }

    // Age
    if (input.age && parseInt(input.age) > 55) {
        recs.push({
            icon: '📅',
            text: 'Given your age, regular cardiac check-ups (at least annually) are recommended. Early detection is key to prevention.'
        });
    }

    // Exercise angina
    if (input.exang && parseInt(input.exang) === 1) {
        recs.push({
            icon: '⚡',
            text: 'You reported exercise-induced angina. Avoid strenuous physical activity until evaluated by your doctor. Guided exercise therapy may be beneficial.'
        });
    }

    // General wellness
    recs.push({
        icon: '❤️',
        text: 'Maintain a healthy lifestyle: exercise regularly (150 min/week), eat a balanced diet, manage stress, get adequate sleep (7-9 hours), and avoid smoking.'
    });

    return recs;
}
