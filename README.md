# AI-Based Crop Suggestion & Soil Health Advisory System 🌱

An intelligent, machine-learning-driven agricultural advisory system that predicts optimal crops based on soil nutrients and climatic parameters. Built with **FastAPI**, **Scikit-Learn (Random Forest)**, **Pandas**, and a modern **trilingual web frontend**.

---

## 📌 Project Architecture

```
pdd/
├── backend/                       # Production FastAPI Backend
│   ├── app/
│   │   ├── config.py              # Environment configuration & paths
│   │   ├── schemas.py             # Pydantic input/output validation schemas
│   │   ├── services/
│   │   │   ├── ml_service.py      # Random Forest inference & suitability checks
│   │   │   ├── weather_service.py # Open-Meteo & regional climate lookups
│   │   │   └── fert_service.py    # Chemical fertilizer stoichiometry calculations
│   │   └── routers/
│   │       ├── predict.py         # POST /api/predict (Crop recommendation)
│   │       ├── weather.py         # GET /api/weather (GPS & city climate sync)
│   │       ├── crops.py           # GET /api/crops (22 crops directory & benchmarks)
│   │       ├── fertilizer.py      # POST /api/fertilizer/calculate (NPK to Urea/DAP/MOP)
│   │       └── analytics.py       # GET /api/analytics (Model benchmark metrics)
│   ├── main.py                    # Master FastAPI entry point (mounts frontend at /)
│   └── test_backend.py            # Backend automated test suite
├── frontend/                      # Modern Trilingual Web Frontend (SPA)
│   ├── index.html                 # Single-page interface with 4 dedicated tabs
│   ├── css/styles.css             # Responsive styling & printable farm report
│   ├── js/app.js                  # Tab routing, API connector & real-time graphs
│   └── data/
│       ├── crops.js               # Profiles & ideal NPK for all 22 crops
│       └── translations.js        # English, हिन्दी (Hindi), and తెలుగు (Telugu)
├── data/
│   └── Crop_recommendation.csv    # 2,200 empirical field records across 22 crops
├── model/
│   ├── crop_rf_model.joblib       # Trained Random Forest model (99.55% accuracy)
│   ├── crop_profiles.json         # Reference ranges for suitability checks
│   ├── model_metadata.json        # Hyperparameters & feature importances
│   └── model_benchmark.json       # Comparative benchmark across 6 ML algorithms
├── src/                           # Core data science pipeline
├── app.py                         # Streamlit analytical dashboard
├── cli.py                         # Terminal interface with CLI arguments
└── requirements.txt
```

---

## 🌾 REST API Endpoints (FastAPI)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/predict` | Predicts optimal crop, alternative crops, and soil nutrient gaps |
| `GET` | `/api/weather` | Real-time weather lookup via City name or GPS coordinates |
| `GET` | `/api/crops` | Complete catalog of 22 supported crops with agronomic benchmarks |
| `POST` | `/api/fertilizer/calculate` | Calculates commercial fertilizer dosages (Urea, DAP, MOP) |
| `GET` | `/api/analytics` | Returns accuracy benchmarks and feature decision weights |
| `GET` | `/api/health` | Service health status check |
| `GET` | `/docs` | Interactive Swagger API documentation |
| `GET` | `/redoc` | Interactive ReDoc documentation |

---

## 🚀 Quick Start Guide

### 1. Launch the Full-Stack Application (FastAPI + Modern Frontend)
```bash
python backend/main.py 8000
```
* **Frontend Application**: [http://localhost:8000](http://localhost:8000)
* **Interactive Swagger API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **ReDoc API Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 2. Run Backend Unit Tests
```bash
python -m unittest backend/test_backend.py
```

### 3. Launch the Streamlit Analytical Dashboard
```bash
streamlit run app.py
```

### 4. Interactive CLI Mode
```bash
python cli.py
```

---

## 🌾 The 6-Stage System Pipeline

### 1. Data Collection
Collects essential soil nutrients, weather parameters, and historical crop yields:
- **Soil Nutrients**: Nitrogen ($N$), Phosphorus ($P$), Potassium ($K$), Soil pH.
- **Weather & Climate**: Ambient Temperature (°C), Relative Humidity (%), Rainfall (mm).
- **Benchmark Dataset**: 2,200 empirical field records across 22 benchmark agricultural crops saved in `data/Crop_recommendation.csv`.

### 2. Data Preprocessing
Cleans and formats features for model consumption:
- Automated missing value check (`isna().sum()`) and duplicate elimination.
- Statistical bounding ($\min, \max, \mu, \sigma$) for each crop to power real-time soil deficiency analysis.
- Stratified 80/20 train/test split with balanced class representation.

### 3. Model Training
Trains and validates the machine learning algorithm:
- **Algorithm**: `RandomForestClassifier` with 120 decision trees.
- **Performance**: **99.55% test accuracy**, **99.64% 5-fold cross-validation**.
- **Model Artifact**: Serialized to `model/crop_rf_model.joblib`.

### 4. Crop Prediction
Inference engine (`src/advisor.py`) that matches user input against model decision boundaries:
- Calculates confidence probabilities across all 22 crop classes.
- Identifies optimal matching thresholds and ranks alternatives.

### 5. User Interface (Farmer-Friendly Form)
Accessible, low-friction forms designed for rural and field conditions:
- **Streamlit Web Dashboard** (`streamlit run app.py`): Interactive sliders, presets, and diagnostic tables.
- **Zero-Dependency Lightweight Web Form** (`python web_server.py`): Mobile-friendly HTML5 form accessible on port 8000.
- **Interactive Terminal Form** (`python cli.py`): Step-by-step terminal prompts with preset agro-climatic zones.

### 6. Result Display
Clear, actionable recommendations presented to the farmer:
- **Top Suggested Crop**: Primary high-confidence recommendation with sowing season and duration.
- **Other Suitable Options**: 2nd and 3rd ranked alternative crops with match percentages.
- **Suitability & Soil Deficiency Breakdown**: Compares actual soil values vs optimal crop requirements.
- **Agronomic & Fertilizer Advice**: Targeted dosages for Urea, DAP, MOP, Agricultural Lime, or drainage interventions.

---

## 🚀 Quick Start Guide

### 1. Launch the Farmer Web Portal (Zero Extra Dependencies)
```bash
python web_server.py
```
Open [http://localhost:8000](http://localhost:8000) in any web browser or smartphone.

### 2. Launch the Streamlit Analytical Dashboard
```bash
streamlit run app.py
```

### 3. Run via Interactive CLI
```bash
python cli.py
```
Or with direct arguments:
```bash
python cli.py --N 90 --P 42 --K 43 --ph 6.5 --temp 25 --humidity 80 --rain 200
```

### 4. Retrain the ML Model
```bash
python src/train.py
```

### 5. Execute Unit Test Suite
```bash
python -m unittest tests/test_crop_system.py
```

---

## 🌿 Supported Crops (22 Benchmark Classes)
- **Cereals & Cash Crops**: Rice, Maize, Cotton, Jute, Coffee
- **Pulses & Legumes**: Chickpea, Kidney Beans, Pigeon Peas, Moth Beans, Mung Bean, Black Gram, Lentil
- **Fruits**: Banana, Mango, Grapes, Apple, Orange, Papaya, Pomegranate, Watermelon, Muskmelon, Coconut
