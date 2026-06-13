"""
Heart Disease Prediction - Flask Web Application
=================================================
Serves the frontend and provides API endpoints for prediction,
authentication, and prediction history.
"""

import os
import json
import pickle
import pandas as pd
from flask import (
    Flask, render_template, request, jsonify,
    session, redirect, url_for
)
from database import init_db, create_user, authenticate_user, \
    get_user_by_id, save_prediction, get_user_predictions, get_prediction_count

# ── App Setup ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'heart-disease-secret-key-change-in-production'

# ── Load ML Model ────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, '..', '..', 'model')

model_path = os.path.join(MODEL_DIR, 'model.pkl')
scaler_path = os.path.join(MODEL_DIR, 'mean_std_values.pkl')

with open(model_path, 'rb') as f:
    model = pickle.load(f)

with open(scaler_path, 'rb') as f:
    mean_std_values = pickle.load(f)

print(f"[OK] Model loaded from {model_path}")
print(f"[OK] Scaler loaded from {scaler_path}")

# ── Feature Configuration ────────────────────────────────────────────────────
FEATURE_ORDER = [
    'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs',
    'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal'
]

# Normal ranges for risk factor analysis
NORMAL_RANGES = {
    'age': {'min': 18, 'max': 55, 'unit': 'years', 'label': 'Age'},
    'trestbps': {'min': 90, 'max': 130, 'unit': 'mm Hg', 'label': 'Resting Blood Pressure'},
    'chol': {'min': 100, 'max': 240, 'unit': 'mg/dl', 'label': 'Cholesterol'},
    'thalach': {'min': 120, 'max': 220, 'unit': 'bpm', 'label': 'Max Heart Rate'},
    'oldpeak': {'min': 0, 'max': 1.5, 'unit': '', 'label': 'ST Depression'},
    'ca': {'min': 0, 'max': 0, 'unit': 'vessels', 'label': 'Major Vessels'},
}

# Initialize database
init_db()


# ── Helper: Login Required ───────────────────────────────────────────────────
def login_required(f):
    """Decorator to require login for a route."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated


# ── Page Routes ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    """Landing page."""
    return render_template('index.html', user=session.get('user_name'))


@app.route('/login')
def login_page():
    """Login page."""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('login.html')


@app.route('/signup')
def signup_page():
    """Signup page."""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('signup.html')


@app.route('/predict')
@login_required
def predict_page():
    """Prediction form page."""
    return render_template('predict.html', user=session.get('user_name'))


@app.route('/results')
@login_required
def results_page():
    """Results page — data passed via query params or session."""
    return render_template('results.html', user=session.get('user_name'))


@app.route('/history')
@login_required
def history_page():
    """Prediction history page."""
    return render_template('history.html', user=session.get('user_name'))


@app.route('/about')
def about_page():
    """About page."""
    return render_template('about.html', user=session.get('user_name'))


@app.route('/profile')
@login_required
def profile_page():
    """Profile page."""
    user = get_user_by_id(session['user_id'])
    count = get_prediction_count(session['user_id'])
    return render_template('profile.html', user=session.get('user_name'),
                           user_data=user, prediction_count=count)


# ── API Routes ───────────────────────────────────────────────────────────────
@app.route('/api/signup', methods=['POST'])
def api_signup():
    """Create a new user account."""
    data = request.get_json()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    user_id = create_user(name, email, password)
    if user_id is None:
        return jsonify({'error': 'Email already registered'}), 409

    session['user_id'] = user_id
    session['user_name'] = name
    return jsonify({'message': 'Account created successfully', 'name': name}), 201


@app.route('/api/login', methods=['POST'])
def api_login():
    """Authenticate user."""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    user = authenticate_user(email, password)
    if user is None:
        return jsonify({'error': 'Invalid email or password'}), 401

    session['user_id'] = user['id']
    session['user_name'] = user['name']
    return jsonify({'message': 'Login successful', 'name': user['name']}), 200


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Log out user."""
    session.clear()
    return jsonify({'message': 'Logged out'}), 200


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """Run prediction using the ML model."""
    if 'user_id' not in session:
        return jsonify({'error': 'Login required'}), 401

    data = request.get_json()

    try:
        # Build DataFrame with exact feature order
        user_input = pd.DataFrame(data={
            'age': [float(data['age'])],
            'sex': [int(data['sex'])],
            'cp': [int(data['cp'])],
            'trestbps': [float(data['trestbps'])],
            'chol': [float(data['chol'])],
            'fbs': [int(data['fbs'])],
            'restecg': [int(data['restecg'])],
            'thalach': [float(data['thalach'])],
            'exang': [int(data['exang'])],
            'oldpeak': [float(data['oldpeak'])],
            'slope': [int(data['slope'])],
            'ca': [int(data['ca'])],
            'thal': [int(data['thal'])]
        })

        # Standardize with saved mean/std (IDENTICAL to original Streamlit app)
        user_input_scaled = (user_input - mean_std_values['mean']) / mean_std_values['std']

        # Predict
        prediction = model.predict(user_input_scaled)
        prediction_proba = model.predict_proba(user_input_scaled)

        result = int(prediction[0])
        confidence = float(prediction_proba[0][1] if result == 1 else prediction_proba[0][0])
        risk_percentage = float(prediction_proba[0][1] * 100)

        # Analyze risk factors
        risk_factors = []
        for feature, ranges in NORMAL_RANGES.items():
            val = float(data[feature])
            if feature == 'thalach':
                # Higher heart rate is better
                if val < ranges['min']:
                    risk_factors.append({
                        'feature': ranges['label'],
                        'value': val,
                        'unit': ranges['unit'],
                        'status': 'warning',
                        'message': f'Below normal range ({ranges["min"]}-{ranges["max"]})'
                    })
                else:
                    risk_factors.append({
                        'feature': ranges['label'],
                        'value': val,
                        'unit': ranges['unit'],
                        'status': 'normal',
                        'message': 'Within normal range'
                    })
            else:
                if val > ranges['max']:
                    risk_factors.append({
                        'feature': ranges['label'],
                        'value': val,
                        'unit': ranges['unit'],
                        'status': 'warning',
                        'message': f'Above normal range ({ranges["min"]}-{ranges["max"]})'
                    })
                else:
                    risk_factors.append({
                        'feature': ranges['label'],
                        'value': val,
                        'unit': ranges['unit'],
                        'status': 'normal',
                        'message': 'Within normal range'
                    })

        # Save to history
        save_prediction(
            session['user_id'],
            json.dumps(data),
            result,
            confidence
        )

        return jsonify({
            'prediction': result,
            'prediction_label': 'Positive' if result == 1 else 'Negative',
            'confidence': round(confidence * 100, 1),
            'risk_percentage': round(risk_percentage, 1),
            'risk_factors': risk_factors,
            'input_data': data
        }), 200

    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500


@app.route('/api/history', methods=['GET'])
def api_history():
    """Get prediction history for logged-in user."""
    if 'user_id' not in session:
        return jsonify({'error': 'Login required'}), 401

    predictions = get_user_predictions(session['user_id'])
    # Parse input_data JSON strings
    for p in predictions:
        p['input_data'] = json.loads(p['input_data'])
    return jsonify({'predictions': predictions}), 200


# ── Run ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n=== Heart Disease Prediction App ===")
    print("Running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
