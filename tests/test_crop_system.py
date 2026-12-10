import os
import sys
import unittest
import numpy as np

# Add src and base directory to path
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from fetch_data import download_or_generate_dataset
from preprocess import load_and_preprocess_data, FEATURE_COLS
from train import train_crop_model, MODEL_PATH
from advisor import CropAdvisor

class TestCropRecommendationSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Ensure dataset and model exist
        cls.csv_path = download_or_generate_dataset()
        if not os.path.exists(MODEL_PATH):
            train_crop_model()
        cls.advisor = CropAdvisor()

    def test_01_dataset_preprocessing(self):
        """Step 2: Preprocess the data - Verify integrity and feature cleanliness"""
        X_train, X_test, y_train, y_test, crop_profiles, full_df = load_and_preprocess_data(self.csv_path)

        self.assertFalse(full_df[FEATURE_COLS].isnull().any().any(), "Features should not contain NaN values")
        self.assertEqual(len(FEATURE_COLS), 7, "Must contain exactly 7 input features")
        self.assertEqual(len(crop_profiles), 50, "Should contain exactly 50 crop profiles")
        self.assertGreater(len(X_train), len(X_test), "Train split must be greater than test split")

    def test_02_random_forest_model(self):
        """Step 3: Machine learning model - Verify trained Random Forest classifier"""
        self.assertTrue(os.path.exists(MODEL_PATH), "Model file should exist")
        self.assertEqual(len(self.advisor.classes), 50, "Model should support 50 crops")

    def test_03_rice_wetland_prediction(self):
        """Step 4: Display crop suggestions - High rainfall wetland should recommend Rice or Jute"""
        rice_input = {
            'N': 85.0, 'P': 48.0, 'K': 40.0,
            'temperature': 24.5, 'humidity': 82.0,
            'ph': 6.4, 'rainfall': 240.0
        }
        res = self.advisor.predict(rice_input, top_k=3)
        self.assertIn(res['recommended_crop'].lower(), ['rice', 'jute'])
        self.assertGreater(res['confidence'], 40.0)
        self.assertEqual(len(res['alternative_crops']), 2)
        self.assertIn('agronomic_advisory', res['suitability_analysis'])

    def test_04_chickpea_dryland_prediction(self):
        """Step 4: Dryland semi-arid conditions should recommend drought-hardy pulses"""
        pulse_input = {
            'N': 35.0, 'P': 65.0, 'K': 80.0,
            'temperature': 19.5, 'humidity': 17.5,
            'ph': 6.8, 'rainfall': 75.0
        }
        res = self.advisor.predict(pulse_input, top_k=3)
        self.assertEqual(res['recommended_crop'].lower(), 'chickpea')
        self.assertGreater(res['confidence'], 60.0)

    def test_05_suitability_and_fertilizer_guidance(self):
        """Verify suitability diagnostic warnings for deficient nutrients"""
        deficient_input = {
            'N': 10.0, 'P': 10.0, 'K': 10.0,  # Deliberately low NPK
            'temperature': 24.0, 'humidity': 80.0,
            'ph': 4.5,  # Highly acidic
            'rainfall': 200.0
        }
        res = self.advisor.predict(deficient_input, top_k=3)
        advisory = res['suitability_analysis']['agronomic_advisory']
        advisory_text = " ".join(advisory)
        self.assertTrue("Lime" in advisory_text or "acidic" in advisory_text or "Nitrogen" in advisory_text)

if __name__ == "__main__":
    unittest.main()
