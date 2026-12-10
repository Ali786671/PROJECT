import os
import sys
import json
import time
import pandas as pd
import numpy as np

# Ensure UTF-8 output encoding for Windows command line
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import cross_val_score

from preprocess import load_and_preprocess_data, FEATURE_COLS

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "Crop_recommendation.csv")
BENCHMARK_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "model", "model_benchmark.json")

def benchmark_models():
    print("=" * 70)
    print("      🧪 PHASE 3: MULTI-MODEL TRAINING & BENCHMARKING      ")
    print("=" * 70)

    X_train, X_test, y_train, y_test, _, full_df = load_and_preprocess_data(DATA_PATH)

    models = {
        "Random Forest": RandomForestClassifier(n_estimators=120, max_depth=16, random_state=42, n_jobs=-1),
        "Decision Tree": DecisionTreeClassifier(max_depth=12, random_state=42),
        "Gaussian Naive Bayes": GaussianNB(),
        "K-Nearest Neighbors": Pipeline([('scaler', StandardScaler()), ('knn', KNeighborsClassifier(n_neighbors=5))]),
        "Support Vector Machine (SVC)": Pipeline([('scaler', StandardScaler()), ('svc', SVC(kernel='rbf', probability=True, random_state=42))]),
        "Logistic Regression": Pipeline([('scaler', StandardScaler()), ('logreg', LogisticRegression(max_iter=1000, random_state=42))])
    }

    results = []

    for name, clf in models.items():
        t0 = time.time()
        clf.fit(X_train, y_train)
        fit_time = time.time() - t0

        y_pred = clf.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='macro', zero_division=0)
        rec = recall_score(y_test, y_pred, average='macro', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)

        # 5-Fold Cross Validation
        cv_scores = cross_val_score(clf, full_df[FEATURE_COLS], full_df['label'], cv=5)
        cv_mean = cv_scores.mean()
        cv_std = cv_scores.std()

        results.append({
            "Model": name,
            "Test Accuracy": round(acc * 100, 2),
            "CV Accuracy": f"{round(cv_mean * 100, 2)}% ± {round(cv_std * 100, 2)}%",
            "Precision": round(prec * 100, 2),
            "Recall": round(rec * 100, 2),
            "F1-Score": round(f1 * 100, 2),
            "Train Time (s)": round(fit_time, 3)
        })

    res_df = pd.DataFrame(results).sort_values(by="Test Accuracy", ascending=False)
    print("\nBenchmark Summary Table:")
    print(res_df.to_string(index=False))

    # Save benchmark metrics
    os.makedirs(os.path.dirname(BENCHMARK_PATH), exist_ok=True)
    with open(BENCHMARK_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved comparative benchmark to: {BENCHMARK_PATH}")
    print("=" * 70)
    return res_df

if __name__ == "__main__":
    benchmark_models()
