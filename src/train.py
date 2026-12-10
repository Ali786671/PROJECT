import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import cross_val_score

from fetch_data import download_or_generate_dataset
from preprocess import load_and_preprocess_data, FEATURE_COLS

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "crop_rf_model.joblib")
PROFILES_PATH = os.path.join(MODEL_DIR, "crop_profiles.json")
METADATA_PATH = os.path.join(MODEL_DIR, "model_metadata.json")

def train_crop_model():
    """
    Step 3: Machine Learning Model
    - Prepares dataset
    - Trains Random Forest Classifier
    - Tests and evaluates on unseen test data
    - Saves model and agronomic profiles for real-time inference
    """
    os.makedirs(MODEL_DIR, exist_ok=True)

    # 1. Ensure dataset exists
    csv_path = download_or_generate_dataset()

    # 2. Preprocess
    print("\n--- Preprocessing Dataset ---")
    X_train, X_test, y_train, y_test, crop_profiles, full_df = load_and_preprocess_data(csv_path)

    # 3. Train Random Forest Classifier
    print("\n--- Training Random Forest Classifier ---")
    rf = RandomForestClassifier(
        n_estimators=120,
        max_depth=16,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    )
    rf.fit(X_train, y_train)

    # 4. Model Evaluation on Test Set
    print("\n--- Evaluating Model ---")
    y_pred = rf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    cv_scores = cross_val_score(rf, full_df[FEATURE_COLS], full_df['label'], cv=5)

    print(f"Test Accuracy Score: {accuracy * 100:.2f}%")
    print(f"5-Fold Cross Validation Accuracy: {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)")
    print("\nClassification Report (Summary):")
    report = classification_report(y_test, y_pred, output_dict=True)
    for crop in sorted(rf.classes_):
        c_rep = report.get(crop, {})
        print(f"  {crop:<15} Precision: {c_rep.get('precision', 0):.2f} | Recall: {c_rep.get('recall', 0):.2f} | F1: {c_rep.get('f1-score', 0):.2f}")

    # 5. Feature Importances
    importances = dict(zip(FEATURE_COLS, [round(float(x), 4) for x in rf.feature_importances_]))
    print("\nFeature Importances:")
    for feat, imp in sorted(importances.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feat:<12}: {imp*100:.2f}%")

    # 6. Save Artifacts
    joblib.dump(rf, MODEL_PATH)
    with open(PROFILES_PATH, "w") as f:
        json.dump(crop_profiles, f, indent=2)

    metadata = {
        "model_type": "RandomForestClassifier",
        "n_estimators": 120,
        "test_accuracy": round(float(accuracy), 4),
        "cv_accuracy_mean": round(float(cv_scores.mean()), 4),
        "classes": list(rf.classes_),
        "features": FEATURE_COLS,
        "feature_importances": importances
    }
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nModel and metadata successfully saved to: {MODEL_DIR}")
    return rf, metadata, crop_profiles

if __name__ == "__main__":
    train_crop_model()
