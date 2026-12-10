import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "model")
DATA_DIR = os.path.join(BASE_DIR, "data")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

MODEL_PATH = os.path.join(MODEL_DIR, "crop_rf_model.joblib")
PROFILES_PATH = os.path.join(MODEL_DIR, "crop_profiles.json")
METADATA_PATH = os.path.join(MODEL_DIR, "model_metadata.json")
BENCHMARK_PATH = os.path.join(MODEL_DIR, "model_benchmark.json")
CSV_PATH = os.path.join(DATA_DIR, "Crop_recommendation.csv")

FEATURE_COLS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
