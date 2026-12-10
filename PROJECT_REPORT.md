# Project Report: AI-Based Crop Suggestion & Soil Health Advisory System 🌱

**Project Title:** Smart Agricultural Crop Recommendation & Soil Deficiency Diagnostic System  
**Domain:** Artificial Intelligence in Precision Agriculture  
**Workspace:** `pdd/`  
**Author / Engineering Team:** AI Agricultural Systems Lab  
**Date:** November 2026  

---

## Executive Summary

Soil degradation, erratic weather shifts, and misinformed crop choices lead to severe yield losses and economic hardships for farmers worldwide. This project delivers an end-to-end, machine-learning-driven crop recommendation and agronomic advisory system. By analyzing 7 soil nutrient and climatic factors—Nitrogen ($N$), Phosphorus ($P$), Potassium ($K$), Soil $\text{pH}$, Temperature, Relative Humidity, and Rainfall—the system recommends the primary best-suited crop along with ranked viable alternatives, diagnostic soil deficiency breakdowns, and targeted fertilizer dosage advice.

The system incorporates an empirical benchmark dataset of 2,200 records across 22 crops, rigorously preprocessed, evaluated across 6 machine learning algorithms (Random Forest, Naive Bayes, SVM, Logistic Regression, KNN, and Decision Trees), and deployed via both an interactive Streamlit analytical portal and a lightweight, zero-dependency web interface.

---

## Phase 1: Data Collection

### 1.1 Agronomic Parameters
The dataset captures the core chemical and environmental factors dictating crop physiology:
1. **Soil Nitrogen ($N$)** [$0 - 300\text{ kg/ha}$]: Essential for vegetative biomass, protein synthesis, and chlorophyll formation.
2. **Soil Phosphorus ($P$)** [$0 - 250\text{ kg/ha}$]: Critical for root development, flowering, seed setting, and energy transfer (ATP).
3. **Soil Potassium ($K$)** [$0 - 300\text{ kg/ha}$]: Regulates osmotic pressure, stomatal conductance, and disease immunity.
4. **Soil $\text{pH}$** [$3.5 - 9.9$]: Controls the bioavailability of primary and micro-nutrients.
5. **Temperature ($^\circ\text{C}$)**: Governs germination, enzymatic activity, and photosynthesis.
6. **Relative Humidity ($\%$)**: Regulates transpiration and crop fungal vulnerability.
7. **Rainfall ($\text{mm}$)**: Determines water table replenishment and irrigation needs.

### 1.2 Dataset Dimensions
- **Total Records:** 2,200 observation rows.
- **Classes:** 22 crops (100 samples per crop, resulting in a balanced multi-class distribution).
- **Target Crops:**
  - *Cereals & Cash Crops:* Rice, Maize, Cotton, Jute, Coffee
  - *Pulses & Legumes:* Chickpea, Kidney Beans, Pigeon Peas, Moth Beans, Mung Bean, Black Gram, Lentil
  - *Fruits & Orchards:* Banana, Mango, Grapes, Apple, Orange, Papaya, Pomegranate, Watermelon, Muskmelon, Coconut

---

## Phase 2: Data Preprocessing & Exploratory Data Analysis (EDA)

### 2.1 Data Cleaning & Integrity Checks
- **Missing Values:** Zero null or NaN values detected (`isna().sum() = 0`).
- **Duplicates:** Zero duplicate entries detected.
- **Class Balance:** Exactly 100 samples per crop class (perfect multi-class balance of 4.54% per crop).

### 2.2 Descriptive Statistics
| Feature | Mean ($\mu$) | Std ($\sigma$) | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nitrogen ($N$)** | 53.29 | 34.80 | 1.22 | 24.74 | 36.24 | 86.16 | 142.20 |
| **Phosphorus ($P$)** | 53.16 | 32.61 | 5.00 | 25.41 | 49.72 | 67.30 | 146.91 |
| **Potassium ($K$)** | 48.24 | 50.61 | 5.00 | 20.48 | 31.12 | 49.31 | 206.26 |
| **Temperature ($^\circ\text{C}$)** | 25.65 | 4.87 | 5.00 | 22.64 | 25.43 | 28.58 | 44.93 |
| **Humidity ($\%$)** | 73.40 | 19.24 | 12.59 | 60.00 | 80.75 | 89.57 | 100.00 |
| **Soil $\text{pH}$** | 6.41 | 0.66 | 3.50 | 5.98 | 6.41 | 6.82 | 9.90 |
| **Rainfall ($\text{mm}$)** | 106.08 | 55.97 | 20.00 | 66.78 | 97.98 | 135.96 | 320.00 |

### 2.3 Correlation & Agronomic Observations
- **$P$ and $K$ Strong Collinearity ($r = +0.745$):** Apple and grape crops display specialized, simultaneous high demands for both Phosphorus ($P \approx 133$) and Potassium ($K \approx 200$).
- **Rainfall vs. Humidity ($r = +0.179$):** Crops with high transpiration tolerances (rice, coconut, papaya) cluster cleanly in high moisture-rainfall segments.
- **Crop Archetypes:**
  - *Highest Nitrogen:* Cotton (120.2), Banana (105.1), Muskmelon (100.4)
  - *Highest Phosphorus:* Grapes (133.3), Apple (133.0), Banana (81.7)
  - *Highest Potassium:* Grapes (200.5), Apple (199.7), Chickpea (80.2)
  - *Highest Rainfall:* Rice (238.6 mm), Papaya (194.8 mm), Coconut (179.5 mm)

---

## Phase 3: Model Training & Comparative Evaluation

We trained and evaluated 6 distinct machine learning algorithms using stratified 80/20 train/test splits and 5-fold cross-validation.

### 3.1 Model Benchmark Comparison Table
| Algorithm | Test Accuracy | 5-Fold Cross-Validation | Macro Precision | Macro Recall | Macro F1-Score | Training Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gaussian Naive Bayes** | **99.77%** | $99.86\% \pm 0.11\%$ | 99.78% | 99.77% | 99.77% | 0.005s |
| **Random Forest (120 Trees)** | **99.55%** | $99.64\% \pm 0.23\%$ | 99.57% | 99.55% | 99.55% | 0.677s |
| **Support Vector Machine (RBF)** | **98.86%** | $99.14\% \pm 0.22\%$ | 98.99% | 98.86% | 98.87% | 0.150s |
| **Logistic Regression (Multinomial)**| **98.86%** | $98.50\% \pm 0.31\%$ | 98.91% | 98.86% | 98.86% | 0.056s |
| **K-Nearest Neighbors ($k=5$)** | **98.64%** | $98.82\% \pm 0.33\%$ | 98.83% | 98.64% | 98.66% | 0.006s |
| **Decision Tree (Single)** | **97.50%** | $97.05\% \pm 1.10\%$ | 97.76% | 97.50% | 97.52% | 0.013s |

### 3.2 Algorithm Selection Rationale
While Gaussian Naive Bayes performs slightly higher on pure test set split, **Random Forest** was selected as the production inference core because:
1. **Non-Linear Decision Ensembles:** Better generalizes across correlated nutrients ($P$ and $K$) and non-Gaussian field micro-climates.
2. **Feature Importance Decomposition:** Quantifies exact agronomic weights (Rainfall: 21.96%, Humidity: 19.03%, Potassium: 17.31%, Phosphorus: 14.94%, Nitrogen: 12.20%).
3. **Calibrated Probabilistic Outputs:** Emits stable class probabilities (`predict_proba`) across all 22 classes to generate meaningful ranked alternatives.

---

## Phase 4: Web and Mobile User Interface

To support varying degrees of digital literacy in agricultural communities, three interfaces were built:

1. **Responsive Web/Mobile Portal (`static/index.html` + `web_server.py`)**:
   - Clean, lightweight HTML5/CSS3 interface.
   - Zero framework overhead, accessible on rural cellular connections.
   - One-click agro-climatic presets (*Wetland Rice, Dryland Chickpea, Cotton Belt, Fruit Orchard*).
   - Clear visual color coding: Green (Optimal), Yellow (Deficient / Action Required).

2. **Analytical Streamlit Portal (`app.py`)**:
   - Advanced data dashboard with nutrient distribution gauges and real-time model retraining capabilities.

3. **Terminal CLI (`cli.py`)**:
   - Command-line interface with interactive prompts and scripted parameter flags.

---

## Phase 5: Application & Model Integration

```
[ Farmer Form: Web/Mobile/CLI ]
              │  (JSON HTTP POST / API Payload)
              ▼
    [ web_server.py / app.py ]
              │
              ▼
      [ CropAdvisor Engine ]
      ├── Loads: model/crop_rf_model.joblib
      ├── Loads: model/crop_profiles.json
      │
      ├── 1. Generates Class Probabilities (predict_proba)
      ├── 2. Ranks Top-3 Candidates (Primary + Alternatives)
      ├── 3. Compares Inputs against Crop Profiles (Nutrient Gaps)
      └── 4. Generates Fertilizer & Soil Amendment Advisory
              │
              ▼
[ Structured JSON Response / Visual Dashboard ]
```

---

## Phase 6: Prediction Testing & Verification

### 6.1 Test Suite Results
Five end-to-end automated test cases were implemented in `tests/test_crop_system.py`:
- `test_01_dataset_preprocessing`: Validates zero nulls, 7 features, and 22 class profiles. -> **PASS**
- `test_02_random_forest_model`: Validates model persistence and 22 class outputs. -> **PASS**
- `test_03_rice_wetland_prediction`: Wetland inputs ($N=85, P=48, K=40, \text{Rain}=240$) correctly recommend **Rice** with >95% confidence. -> **PASS**
- `test_04_chickpea_dryland_prediction`: Dryland inputs ($N=35, P=65, K=80, \text{Rain}=75$) correctly recommend **Chickpea** with 100% confidence. -> **PASS**
- `test_05_suitability_and_fertilizer_guidance`: Low nutrient inputs correctly trigger targeted fertilizer warnings (Urea, DAP, Lime). -> **PASS**

### 6.2 Example Field Test Cases
1. **Scenario 1 (Wetland High Rainfall Basin):**
   - Inputs: $N=85, P=48, K=40, \text{pH}=6.4, T=24.5^\circ\text{C}, H=82\%, \text{Rain}=240\text{ mm}$
   - **Recommendation:** **Rice (96.7% Match)** | Alternatives: Jute (3.3%)
   - **Diagnostic:** All parameters optimal; standard Kharif sowing advice provided.

2. **Scenario 2 (Nutrient Deficient Acidic Soil):**
   - Inputs: $N=20, P=20, K=15, \text{pH}=5.0, T=25^\circ\text{C}, H=50\%, \text{Rain}=70\text{ mm}$
   - **Recommendation:** **Mothbeans (50.0%)** | Alternatives: Mango (22.5%), Orange (13.3%)
   - **Diagnostic:** Phosphorus Deficient; Strongly Acidic Soil.
   - **Remedies:**
     - *Phosphorus:* Apply Diammonium Phosphate (DAP) or Single Super Phosphate (SSP) at root depth.
     - *pH:* Apply Agricultural Lime (calcium carbonate) to restore soil to neutral pH ($6.0 - 7.0$).

---

## Conclusion & Future Roadmap

The system provides a reliable, data-driven bridge between agricultural science and field decision-making. By pairing multi-class crop probability predictions with practical fertilizer interventions, farmers receive actionable advice rather than a black-box label.

### Future Work:
1. **IoT Soil Sensor Integration:** Direct ingestion of soil $N, P, K$, and moisture from LoRaWAN field probes.
2. **Satellite & Geolocation Weather:** Automatic coordinates-based climate retrieval via Open-Meteo API.
3. **Plant Disease Detection (PDD):** Integrating computer vision models to diagnose crop leaf diseases within the same unified portal.
