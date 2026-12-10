import os
import json
import joblib
import pandas as pd
import numpy as np
from preprocess import FEATURE_COLS

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "crop_rf_model.joblib")
PROFILES_PATH = os.path.join(BASE_DIR, "model", "crop_profiles.json")

CROP_DESCRIPTIONS = {
    # Cereals & Millets
    'rice': {'season': 'Kharif (Monsoon)', 'water': 'High (Standing water, 180-300 mm)', 'duration': '100-150 days', 'soil': 'Clayey loam with high water holding capacity'},
    'wheat': {'season': 'Rabi (Winter)', 'water': 'Moderate (50-90 mm, 4-6 irrigations)', 'duration': '110-140 days', 'soil': 'Well-drained fertile loamy to clayey loam soil'},
    'barley': {'season': 'Rabi (Winter)', 'water': 'Low to Moderate (40-70 mm, drought hardy)', 'duration': '90-120 days', 'soil': 'Sandy loam to light clay soil, tolerates salinity'},
    'maize': {'season': 'Kharif / Rabi', 'water': 'Moderate (60-110 mm)', 'duration': '90-120 days', 'soil': 'Well-drained fertile loamy soil'},
    'sorghum': {'season': 'Kharif / Rabi', 'water': 'Low to Moderate (45-80 mm, drought tolerant)', 'duration': '95-120 days', 'soil': 'Clayey loam to sandy loam soil'},
    'pearlmillet': {'season': 'Kharif (Arid / Semi-Arid)', 'water': 'Very Low (35-65 mm, heat hardy)', 'duration': '75-90 days', 'soil': 'Sandy to shallow black soil'},
    'fingermillet': {'season': 'Kharif / Rabi', 'water': 'Low to Moderate (50-90 mm, climate resilient)', 'duration': '105-135 days', 'soil': 'Red, lateritic, and sandy loam soils'},
    # Pulses & Legumes
    'chickpea': {'season': 'Rabi (Winter)', 'water': 'Low (65-95 mm, drought tolerant)', 'duration': '90-110 days', 'soil': 'Sandy loam to clay loam, avoids waterlogging'},
    'kidneybeans': {'season': 'Rabi / Kharif', 'water': 'Moderate (60-150 mm)', 'duration': '80-120 days', 'soil': 'Rich, light, well-drained soil'},
    'pigeonpeas': {'season': 'Kharif', 'water': 'Moderate (90-200 mm)', 'duration': '150-180 days', 'soil': 'Deep, well-drained loamy to black soils'},
    'mothbeans': {'season': 'Kharif (Arid)', 'water': 'Very Low (30-75 mm, highly drought hardy)', 'duration': '75-90 days', 'soil': 'Sandy, marginal soils'},
    'mungbean': {'season': 'Zaid (Summer) / Kharif', 'water': 'Low to Moderate (35-60 mm)', 'duration': '60-75 days', 'soil': 'Well-drained loamy soil, fixes nitrogen'},
    'blackgram': {'season': 'Kharif / Rabi', 'water': 'Moderate (60-75 mm)', 'duration': '70-90 days', 'soil': 'Loamy and clayey soils'},
    'lentil': {'season': 'Rabi', 'water': 'Low (35-55 mm)', 'duration': '110-130 days', 'soil': 'Alluvium to heavy black soils'},
    'soybean': {'season': 'Kharif', 'water': 'Moderate to High (70-120 mm)', 'duration': '90-115 days', 'soil': 'Fertile, well-drained loamy soil'},
    # Oilseeds
    'groundnut': {'season': 'Kharif / Zaid', 'water': 'Moderate (50-85 mm)', 'duration': '100-130 days', 'soil': 'Well-drained sandy loam or light red soil'},
    'mustard': {'season': 'Rabi (Winter)', 'water': 'Low to Moderate (30-60 mm)', 'duration': '90-110 days', 'soil': 'Loam to clay loam soils with neutral pH'},
    'sunflower': {'season': 'Kharif / Rabi / Zaid', 'water': 'Moderate (50-80 mm)', 'duration': '80-100 days', 'soil': 'Deep fertile, well-drained neutral soil'},
    'sesame': {'season': 'Kharif / Summer', 'water': 'Low (30-55 mm, drought hardy)', 'duration': '80-100 days', 'soil': 'Light sandy loam with good aeration'},
    # Commercial & Cash Crops
    'cotton': {'season': 'Kharif', 'water': 'Moderate (60-100 mm)', 'duration': '150-180 days', 'soil': 'Black cotton soil (vertisol) or alluvial soil'},
    'jute': {'season': 'Kharif', 'water': 'High (150-200 mm humid)', 'duration': '120-150 days', 'soil': 'New alluvial or sandy loam with river silt'},
    'sugarcane': {'season': 'Annual / Multi-season', 'water': 'Very High (150-250 mm regular irrigation)', 'duration': '10-14 months', 'soil': 'Deep fertile loam or clay loam with high organic matter'},
    'coffee': {'season': 'Highlands / Shade plantation', 'water': 'High (115-200 mm)', 'duration': 'Perennial shrub', 'soil': 'Porous, rich volcanic or forest loam'},
    'tea': {'season': 'Humid highlands / Hill slopes', 'water': 'High (150-250 mm, well-distributed)', 'duration': 'Perennial shrub', 'soil': 'Acidic, deep porous organic loam'},
    'tobacco': {'season': 'Rabi / Spring', 'water': 'Moderate (50-80 mm)', 'duration': '100-130 days', 'soil': 'Well-drained sandy loam rich in potassium'},
    # Fruits & Plantation
    'apple': {'season': 'Temperate / Hill tracts', 'water': 'Moderate (100-125 mm)', 'duration': 'Perennial fruit', 'soil': 'Loamy soil rich in organic matter'},
    'banana': {'season': 'Year-round', 'water': 'Very High (regular irrigation, 90-120 mm)', 'duration': '10-12 months', 'soil': 'Rich, friable loamy soil with high organic matter'},
    'grapes': {'season': 'Subtropical / Temperate', 'water': 'Moderate (65-75 mm, drip preferred)', 'duration': 'Vineyard crop', 'soil': 'Well-drained sandy to clay loam'},
    'mango': {'season': 'Summer harvest (Perennial)', 'water': 'Moderate (85-105 mm)', 'duration': 'Orchard tree', 'soil': 'Deep alluvial or red loamy soil'},
    'orange': {'season': 'Subtropical / Tropical', 'water': 'Moderate (100-120 mm)', 'duration': 'Citrus tree', 'soil': 'Light loam or sandy loam with good drainage'},
    'papaya': {'season': 'Tropical (Year-round)', 'water': 'High (140-250 mm, sensitive to waterlogging)', 'duration': '10-12 months', 'soil': 'Well-drained rich sandy loam'},
    'pomegranate': {'season': 'Perennial / All Season', 'water': 'Moderate (100-115 mm)', 'duration': 'Orchard crop', 'soil': 'Well-drained sandy loam to deep loamy soils'},
    'watermelon': {'season': 'Zaid (Summer)', 'water': 'Moderate (40-60 mm)', 'duration': '80-100 days', 'soil': 'Sandy loam with good drainage'},
    'muskmelon': {'season': 'Zaid (Summer)', 'water': 'Moderate (20-30 mm during ripening)', 'duration': '70-90 days', 'soil': 'Sandy loam or alluvial soil'},
    'guava': {'season': 'Tropical / Subtropical', 'water': 'Moderate (70-110 mm)', 'duration': 'Perennial fruit', 'soil': 'Well-drained alluvial, loam or clay loam'},
    'pineapple': {'season': 'Humid tropical', 'water': 'Moderate to High (100-160 mm)', 'duration': '14-18 months', 'soil': 'Well-drained acidic sandy loam'},
    'coconut': {'season': 'Coastal / Tropical', 'water': 'High (130-225 mm)', 'duration': 'Perennial palm', 'soil': 'Sandy loam, alluvial, and coastal sands'},
    'cashew': {'season': 'Tropical / Coastal', 'water': 'Low to Moderate (60-120 mm)', 'duration': 'Perennial tree', 'soil': 'Laterite, red sandy loam or coastal soils'},
    # Vegetables & Tubers
    'potato': {'season': 'Rabi (Winter)', 'water': 'Moderate (45-80 mm)', 'duration': '90-120 days', 'soil': 'Well-drained sandy loam rich in potassium'},
    'tomato': {'season': 'All Seasons (Rabi / Kharif)', 'water': 'Moderate (60-100 mm)', 'duration': '90-130 days', 'soil': 'Well-drained loamy soil with organic humus'},
    'onion': {'season': 'Rabi / Kharif', 'water': 'Moderate (40-75 mm)', 'duration': '100-140 days', 'soil': 'Friable, well-drained sandy loam to clay loam'},
    'garlic': {'season': 'Rabi (Winter)', 'water': 'Low to Moderate (35-65 mm)', 'duration': '120-150 days', 'soil': 'Rich, loose, well-drained loamy soil'},
    'brinjal': {'season': 'Kharif / Rabi / Summer', 'water': 'Moderate (60-100 mm)', 'duration': '100-140 days', 'soil': 'Silt loam to clay loam rich in organic matter'},
    'cauliflower': {'season': 'Rabi (Winter / Cool)', 'water': 'Moderate (50-80 mm)', 'duration': '85-120 days', 'soil': 'Deep fertile loamy soil with high moisture retention'},
    'cabbage': {'season': 'Rabi (Winter / Cool)', 'water': 'Moderate (50-85 mm)', 'duration': '90-120 days', 'soil': 'Fertile, moist, well-drained loam or clay loam'},
    'carrot': {'season': 'Rabi (Winter)', 'water': 'Moderate (40-70 mm)', 'duration': '80-100 days', 'soil': 'Deep, loose, stone-free sandy loam'},
    # Spices & Condiments
    'chilli': {'season': 'Kharif / Rabi', 'water': 'Moderate (60-110 mm)', 'duration': '120-160 days', 'soil': 'Well-drained sandy loam to black clay soil'},
    'turmeric': {'season': 'Kharif (Monsoon)', 'water': 'High (120-180 mm)', 'duration': '240-270 days (8-9 months)', 'soil': 'Rich, friable, loose loamy or alluvial soil'},
    'ginger': {'season': 'Kharif (Monsoon)', 'water': 'High (130-200 mm)', 'duration': '210-240 days (7-8 months)', 'soil': 'Warm, humid, well-drained rich sandy loam'},
    'cardamom': {'season': 'Humid evergreen forests', 'water': 'High (150-280 mm)', 'duration': 'Perennial spice', 'soil': 'Rich forest loam with abundant humus and canopy shade'}
}

class CropAdvisor:
    def __init__(self, model_path: str = MODEL_PATH, profiles_path: str = PROFILES_PATH):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}. Please run train.py first.")
        self.model = joblib.load(model_path)
        self.classes = list(self.model.classes_)
        if os.path.exists(profiles_path):
            with open(profiles_path, "r") as f:
                self.profiles = json.load(f)
        else:
            self.profiles = {}

    def predict(self, soil_weather_data: dict, top_k: int = 3) -> dict:
        """
        Step 4: Display crop suggestions
        Takes N, P, K, temperature, humidity, ph, rainfall
        Returns:
        - Primary recommended crop with confidence score
        - Ranked alternative crops
        - Parameter-by-parameter suitability & agronomic advice
        """
        input_df = pd.DataFrame([{
            'N': float(soil_weather_data['N']),
            'P': float(soil_weather_data['P']),
            'K': float(soil_weather_data['K']),
            'temperature': float(soil_weather_data['temperature']),
            'humidity': float(soil_weather_data['humidity']),
            'ph': float(soil_weather_data['ph']),
            'rainfall': float(soil_weather_data['rainfall'])
        }])[FEATURE_COLS]

        probabilities = self.model.predict_proba(input_df)[0]
        top_indices = np.argsort(probabilities)[::-1][:top_k]

        ranked_suggestions = []
        for idx in top_indices:
            crop_name = self.classes[idx]
            conf = float(probabilities[idx])
            ranked_suggestions.append({
                'crop': crop_name,
                'confidence': round(conf * 100, 2),
                'details': CROP_DESCRIPTIONS.get(crop_name, {})
            })

        recommended_crop = ranked_suggestions[0]['crop']
        recommended_conf = ranked_suggestions[0]['confidence']
        alternative_crops = ranked_suggestions[1:]

        # Analyze Suitability for primary recommended crop
        suitability = self._evaluate_suitability(soil_weather_data, recommended_crop)

        return {
            'inputs': soil_weather_data,
            'recommended_crop': recommended_crop.title(),
            'confidence': recommended_conf,
            'crop_profile': CROP_DESCRIPTIONS.get(recommended_crop, {}),
            'alternative_crops': [
                {
                    'crop': alt['crop'].title(),
                    'confidence': alt['confidence'],
                    'details': alt['details']
                } for alt in alternative_crops
            ],
            'suitability_analysis': suitability
        }

    def _evaluate_suitability(self, inputs: dict, crop: str) -> dict:
        profile = self.profiles.get(crop, {})
        analysis = {}
        tips = []

        param_labels = {
            'N': ('Nitrogen (N)', 'kg/ha'),
            'P': ('Phosphorus (P)', 'kg/ha'),
            'K': ('Potassium (K)', 'kg/ha'),
            'ph': ('Soil pH', 'pH units'),
            'temperature': ('Temperature', '°C'),
            'humidity': ('Humidity', '%'),
            'rainfall': ('Rainfall', 'mm')
        }

        for param in FEATURE_COLS:
            val = float(inputs[param])
            lbl, unit = param_labels.get(param, (param, ''))
            param_stat = profile.get(param, None)

            if param_stat:
                p_min = param_stat['min']
                p_max = param_stat['max']
                p_mean = param_stat['mean']

                # Categorize match
                if val < p_min:
                    status = "Low / Deficient"
                    flag = "warning"
                elif val > p_max:
                    status = "High / Excess"
                    flag = "warning"
                else:
                    status = "Optimal"
                    flag = "success"

                analysis[param] = {
                    'label': lbl,
                    'unit': unit,
                    'actual': round(val, 2),
                    'ideal_min': round(p_min, 1),
                    'ideal_max': round(p_max, 1),
                    'ideal_mean': round(p_mean, 1),
                    'status': status,
                    'flag': flag
                }
            else:
                analysis[param] = {
                    'label': lbl,
                    'unit': unit,
                    'actual': round(val, 2),
                    'status': 'Normal',
                    'flag': 'info'
                }

        # Generate actionable agronomic fertilizer & amendment tips
        n_stat = analysis.get('N', {}).get('status', '')
        p_stat = analysis.get('P', {}).get('status', '')
        k_stat = analysis.get('K', {}).get('status', '')
        ph_stat = analysis.get('ph', {}).get('status', '')
        rain_stat = analysis.get('rainfall', {}).get('status', '')

        if "Low" in n_stat:
            tips.append(f"Nitrogen is low for {crop.title()}. Apply Urea (46% N) or well-rotted farmyard manure (FYM) before sowing.")
        elif "High" in n_stat:
            tips.append(f"Nitrogen is abundant. Avoid excessive nitrogenous fertilizers to prevent vegetative lodging and disease vulnerability.")

        if "Low" in p_stat:
            tips.append(f"Phosphorus is deficient. Apply Diammonium Phosphate (DAP) or Single Super Phosphate (SSP) at root depth during land preparation.")

        if "Low" in k_stat:
            tips.append(f"Potassium is low. Apply Muriate of Potash (MOP) to boost plant immunity, water retention, and grain/fruit quality.")

        actual_ph = float(inputs['ph'])
        if actual_ph < 5.5:
            tips.append("Soil is strongly acidic. Apply Agricultural Lime (calcium carbonate) or dolomite to raise pH towards neutral (6.0 - 7.0).")
        elif actual_ph > 8.0:
            tips.append("Soil is alkaline. Apply Gypsum (calcium sulfate) or organic compost to lower alkalinity and improve micronutrient availability.")
        else:
            tips.append("Soil pH is in a healthy, neutral agronomic range for nutrient absorption.")

        if "Low" in rain_stat:
            tips.append("Local rainfall is below optimal requirement. Supplemental irrigation (drip or sprinkler) is advised during critical growth stages.")
        elif "High" in rain_stat:
            tips.append("Rainfall is high. Ensure proper field drainage to avoid root rot or waterlogging.")

        return {
            'parameters': analysis,
            'agronomic_advisory': tips
        }
