# Execution Guide — HeartGuard AI

## Prerequisites

- Python 3.6 or later
- pip (Python package manager)
- Git (optional, for cloning)

---

## Step 1: Clone the Repository

```bash
git clone https://github.com/mohit22500/Heart_disease_Prediction_Project.git
cd Heart_disease_Prediction_Project
```

---

## Step 2: Create Virtual Environment

```bash
python -m venv venv
```

---

## Step 3: Activate Virtual Environment

**Windows (PowerShell):**
```bash
.\venv\Scripts\Activate
```

**Windows (CMD):**
```bash
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

> You should see `(venv)` appear in your terminal prompt.

---

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 5: Run the Application

```bash
cd code/website
python app.py
```

You should see:
```
[OK] Model loaded from ...
[OK] Scaler loaded from ...

=== Heart Disease Prediction App ===
Running at http://localhost:5000
```

---

## Step 6: Open in Browser

Open your browser and go to:

```
http://localhost:5000
```

---

## Step 7: Using the App

1. **Sign Up** — Create a new account on the signup page
2. **Login** — Sign in with your credentials
3. **Predict** — Fill the 4-step health form and get your prediction
4. **Results** — View your risk assessment with gauge, risk factors, and recommendations
5. **History** — Track your past predictions
6. **Profile** — View your account info

---

## Stop the Server

Press `Ctrl + C` in the terminal to stop the server.

---

## Deactivate Virtual Environment

```bash
deactivate
```

---

## Quick Run (All-in-One)

If the project is already set up, just run:

```bash
cd Heart_disease_Prediction_Project
.\venv\Scripts\Activate
cd code/website
python app.py
```

Then open **http://localhost:5000** in your browser.
