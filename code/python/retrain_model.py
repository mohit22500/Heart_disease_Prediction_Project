"""
Heart Disease Prediction - Model Retraining Script
====================================================
Backs up existing models, trains Random Forest & GradientBoosting
(with GridSearchCV), evaluates, picks the best, and saves.
"""

import os
import shutil
import pickle
import warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))

DATA_PATH = os.path.join(PROJECT_ROOT, "data", "heart.csv")
MODEL_DIR = os.path.join(PROJECT_ROOT, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "mean_std_values.pkl")

SEED = 42
np.random.seed(SEED)

# ── 1. Back up existing model files ──────────────────────────────────────────
print("=" * 70)
print("STEP 1 — Backing up existing model files")
print("=" * 70)

for src, tag in [(MODEL_PATH, "model_knn_backup.pkl"),
                 (SCALER_PATH, "mean_std_values_backup.pkl")]:
    dst = os.path.join(MODEL_DIR, tag)
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  ✓ {os.path.basename(src)}  →  {tag}")
    else:
        print(f"  ⚠ {os.path.basename(src)} not found — skipping backup")

# ── 2. Load data ─────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 2 — Loading data")
print("=" * 70)

df = pd.read_csv(DATA_PATH)
print(f"  Dataset shape : {df.shape}")
print(f"  Columns       : {list(df.columns)}")
print(f"  Target dist.  :\n{df['target'].value_counts().to_string()}")

X = df.drop("target", axis=1)
y = df["target"]

# ── 3. Train/test split ──────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 3 — Train / Test split (80/20)")
print("=" * 70)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=SEED
)
print(f"  Train set : {X_train.shape[0]} samples")
print(f"  Test set  : {X_test.shape[0]} samples")

# ── 4. Feature scaling ───────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 4 — StandardScaler (fit on train only)")
print("=" * 70)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("  ✓ Scaler fitted.")

# ── 5. Model training with GridSearchCV ───────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 5 — Training models with GridSearchCV")
print("=" * 70)

results = {}

# --- Random Forest ---
print("\n  ▸ Random Forest …")
rf_params = {
    "n_estimators": [50, 100, 200],
    "max_depth": [5, 10, 15, None],
    "min_samples_split": [2, 5, 10],
}
rf_grid = GridSearchCV(
    RandomForestClassifier(random_state=SEED),
    rf_params,
    cv=5,
    scoring="accuracy",
    n_jobs=-1,
    verbose=0,
)
rf_grid.fit(X_train_scaled, y_train)
print(f"    Best params : {rf_grid.best_params_}")
print(f"    Best CV acc : {rf_grid.best_score_:.4f}")
results["RandomForest"] = rf_grid

# --- Try XGBoost, fall back to GradientBoosting ---
try:
    from xgboost import XGBClassifier

    print("\n  ▸ XGBoost …")
    xgb_params = {
        "n_estimators": [50, 100, 200],
        "max_depth": [3, 5, 7],
        "learning_rate": [0.01, 0.1, 0.2],
    }
    xgb_grid = GridSearchCV(
        XGBClassifier(
            random_state=SEED,
            use_label_encoder=False,
            eval_metric="logloss",
        ),
        xgb_params,
        cv=5,
        scoring="accuracy",
        n_jobs=-1,
        verbose=0,
    )
    xgb_grid.fit(X_train_scaled, y_train)
    print(f"    Best params : {xgb_grid.best_params_}")
    print(f"    Best CV acc : {xgb_grid.best_score_:.4f}")
    results["XGBoost"] = xgb_grid

except ImportError:
    print("\n  ▸ XGBoost not available — using GradientBoosting instead …")
    gb_params = {
        "n_estimators": [50, 100, 200],
        "max_depth": [3, 5, 7],
        "learning_rate": [0.01, 0.1, 0.2],
        "min_samples_split": [2, 5, 10],
    }
    gb_grid = GridSearchCV(
        GradientBoostingClassifier(random_state=SEED),
        gb_params,
        cv=5,
        scoring="accuracy",
        n_jobs=-1,
        verbose=0,
    )
    gb_grid.fit(X_train_scaled, y_train)
    print(f"    Best params : {gb_grid.best_params_}")
    print(f"    Best CV acc : {gb_grid.best_score_:.4f}")
    results["GradientBoosting"] = gb_grid

# ── 6. Select best model ─────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 6 — Selecting the best model")
print("=" * 70)

best_name = max(results, key=lambda k: results[k].best_score_)
best_grid = results[best_name]
best_model = best_grid.best_estimator_

print(f"  ★ Winner : {best_name}  (CV accuracy = {best_grid.best_score_:.4f})")

# ── 7. Evaluation on test set ────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 7 — Evaluation on held-out test set")
print("=" * 70)

y_pred = best_model.predict(X_test_scaled)
y_proba = best_model.predict_proba(X_test_scaled)

acc  = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, average="weighted")
rec  = recall_score(y_test, y_pred, average="weighted")
f1   = f1_score(y_test, y_pred, average="weighted")
cm   = confusion_matrix(y_test, y_pred)

print(f"\n  Accuracy  : {acc:.4f}")
print(f"  Precision : {prec:.4f}")
print(f"  Recall    : {rec:.4f}")
print(f"  F1 Score  : {f1:.4f}")
print(f"\n  Confusion Matrix:\n{cm}")
print(f"\n  Classification Report:\n{classification_report(y_test, y_pred)}")

# ── 8. 5-fold cross-validation on full training data ─────────────────────────
print("=" * 70)
print("STEP 8 — 5-Fold Cross-Validation (full training set)")
print("=" * 70)

cv_scores = cross_val_score(best_model, X_train_scaled, y_train, cv=5, scoring="accuracy")
print(f"  Fold scores : {cv_scores}")
print(f"  Mean CV acc : {cv_scores.mean():.4f}  ±  {cv_scores.std():.4f}")

# ── 9. Verify .predict() and .predict_proba() ────────────────────────────────
print("\n" + "=" * 70)
print("STEP 9 — Verifying model API compatibility")
print("=" * 70)

assert hasattr(best_model, "predict"), "Model lacks .predict()"
assert hasattr(best_model, "predict_proba"), "Model lacks .predict_proba()"
print("  ✓ .predict()       supported")
print("  ✓ .predict_proba() supported")

# ── 10. Save model & scaler ──────────────────────────────────────────────────
print("\n" + "=" * 70)
print("STEP 10 — Saving model and scaler")
print("=" * 70)

with open(MODEL_PATH, "wb") as f:
    pickle.dump(best_model, f)
print(f"  ✓ Model saved to {MODEL_PATH}")

mean_std = {"mean": scaler.mean_, "std": scaler.scale_}
with open(SCALER_PATH, "wb") as f:
    pickle.dump(mean_std, f)
print(f"  ✓ Scaler saved to {SCALER_PATH}")

# ── 11. Quick sanity check — reload & predict ────────────────────────────────
print("\n" + "=" * 70)
print("STEP 11 — Sanity check (reload & predict)")
print("=" * 70)

with open(MODEL_PATH, "rb") as f:
    loaded_model = pickle.load(f)
with open(SCALER_PATH, "rb") as f:
    loaded_scaler = pickle.load(f)

sample = X_test.iloc[:3].values
sample_scaled = (sample - loaded_scaler["mean"]) / loaded_scaler["std"]
preds = loaded_model.predict(sample_scaled)
probs = loaded_model.predict_proba(sample_scaled)
print(f"  Predictions  : {preds}")
print(f"  Probabilities: {probs}")
print(f"  Ground truth : {y_test.iloc[:3].values}")

print("\n" + "=" * 70)
print("✅  RETRAINING COMPLETE — all files saved successfully.")
print("=" * 70)
