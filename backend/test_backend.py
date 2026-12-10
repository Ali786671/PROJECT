import os
import sys
import unittest

# Add project root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.app.services.ml_service import ml_service
from backend.app.services.weather_service import fetch_weather_by_city, fetch_weather_by_coordinates
from backend.app.services.fert_service import calculate_fertilizer_dosages
from backend.app.services.auth_service import authenticate_user, register_user
from backend.app.services.disease_service import DiseaseAnalyzer, DISEASE_CATALOG
from backend.app.config import MODEL_PATH, PROFILES_PATH

class TestBackendServices(unittest.TestCase):
    def test_01_model_loaded(self):
        """Verify Random Forest model and classes exist in backend service"""
        self.assertTrue(os.path.exists(MODEL_PATH))
        self.assertEqual(len(ml_service.classes), 50)

    def test_02_predict_rice(self):
        """Test prediction endpoint logic for wetland conditions (Rice)"""
        inputs = {
            'N': 85.0, 'P': 48.0, 'K': 40.0,
            'ph': 6.4, 'temperature': 24.5,
            'humidity': 82.0, 'rainfall': 240.0,
            'location': 'Amritsar, Punjab'
        }
        res = ml_service.predict_crops(inputs, top_k=3)
        self.assertIn(res['recommended_crop'].lower(), ['rice', 'jute'])
        self.assertGreater(res['confidence'], 50.0)
        self.assertEqual(len(res['alternative_crops']), 2)
        self.assertEqual(res['location'], 'Amritsar, Punjab')

    def test_03_predict_chickpea(self):
        """Test dryland conditions (Chickpea)"""
        inputs = {
            'N': 35.0, 'P': 65.0, 'K': 80.0,
            'ph': 6.8, 'temperature': 19.5,
            'humidity': 17.5, 'rainfall': 75.0
        }
        res = ml_service.predict_crops(inputs, top_k=3)
        self.assertEqual(res['recommended_crop'].lower(), 'chickpea')
        self.assertGreater(res['confidence'], 80.0)

    def test_04_weather_service(self):
        """Test weather service for regional Indian agricultural hubs"""
        punjab = fetch_weather_by_city("punjab")
        self.assertTrue(punjab['success'])
        self.assertEqual(punjab['temperature'], 22.0)
        self.assertEqual(punjab['rainfall'], 95.0)

        coords = fetch_weather_by_coordinates(17.3850, 78.4867, "Hyderabad, Telangana")
        self.assertTrue(coords['success'])
        self.assertIn("Hyderabad", coords['location'])

    def test_05_fertilizer_service(self):
        """Test fertilizer calculation logic for 2.0 Acres of Rice"""
        res = calculate_fertilizer_dosages(
            crop_id='rice',
            area=2.0,
            unit='acre',
            current_n=50.0,  # deficit = 30
            current_p=20.0,  # deficit = 28
            current_k=20.0   # deficit = 20
        )
        self.assertEqual(res['crop'], 'Rice')
        self.assertGreater(res['urea_kg'], 0)
        self.assertGreater(res['dap_kg'], 0)
        self.assertGreater(res['mop_kg'], 0)
        self.assertIn("Apply", res['summary'])

    def test_06_auth_service(self):
        """Test authentication and user registration"""
        # Test demo farmer authentication with name, email, password
        auth_res = authenticate_user("farmer@agro.ai", "farmer123", name="Ramesh Kumar")
        self.assertTrue(auth_res['success'])
        self.assertEqual(auth_res['user']['name'], "Ramesh Kumar")
        self.assertEqual(auth_res['user']['email'], "farmer@agro.ai")
        self.assertIn("token", auth_res)

        # Test invalid password rejection
        bad_res = authenticate_user("farmer@agro.ai", "wrongpwd")
        self.assertFalse(bad_res['success'])

        # Test registration
        reg_res = register_user("Ananya Rao", "ananya@test.com", "secret123", "Guntur, Andhra Pradesh")
        if reg_res['success']:
            self.assertEqual(reg_res['user']['name'], "Ananya Rao")
            self.assertEqual(reg_res['user']['farm_location'], "Guntur, Andhra Pradesh")

    def test_07_disease_detection_service(self):
        """Test Real-Time Computer Vision Leaf Image Diagnosis"""
        # Test synthetic early blight leaf analysis
        leaf_eb = DiseaseAnalyzer.generate_synthetic_leaf('tomato_early_blight')
        res_eb = DiseaseAnalyzer.analyze_image(leaf_eb, crop_hint='tomato')
        self.assertTrue(res_eb['success'])
        self.assertFalse(res_eb['is_healthy'])
        self.assertEqual(res_eb['disease_id'], 'tomato_early_blight')
        self.assertGreater(res_eb['confidence'], 80.0)
        self.assertGreater(len(res_eb['organic_remedies']), 0)
        self.assertGreater(len(res_eb['chemical_remedies']), 0)
        self.assertTrue(res_eb['annotated_image'].startswith("data:image/jpeg;base64,"))

        # Test Graph and Diagram Metrics
        self.assertIn("healthy_pct", res_eb['tissue_composition'])
        self.assertIn("necrotic_pct", res_eb['tissue_composition'])
        self.assertGreater(len(res_eb['spectral_histogram']['bins']), 0)
        self.assertIn("current_stage", res_eb['lifecycle_stage'])
        self.assertIn("pathway", res_eb['decision_matrix'])

        # Test healthy leaf analysis
        leaf_hl = DiseaseAnalyzer.generate_synthetic_leaf('healthy_leaf')
        res_hl = DiseaseAnalyzer.analyze_image(leaf_hl)
        self.assertTrue(res_hl['success'])
        self.assertTrue(res_hl['is_healthy'])
        self.assertEqual(res_hl['disease_id'], 'healthy_leaf')
        self.assertGreater(res_hl['confidence'], 85.0)

        # Test sample library
        samples = DiseaseAnalyzer.get_sample_library()
        self.assertGreaterEqual(len(samples), 5)

    def test_08_weather_by_ip(self):
        """Test IP geolocation & fallback weather detection"""
        from backend.app.services.weather_service import detect_weather_by_ip
        res = detect_weather_by_ip("127.0.0.1")
        self.assertTrue(res['success'])
        self.assertIn('latitude', res)
        self.assertIn('longitude', res)
        self.assertIn('agro_climatic_zone', res)

    def test_09_coordinate_parsing(self):
        """Test coordinate regex extraction in router"""
        from backend.app.routers.weather import parse_coordinate_str
        self.assertEqual(parse_coordinate_str("28.6139, 77.2090"), (28.6139, 77.2090))
        self.assertEqual(parse_coordinate_str("17.3850 N, 78.4867 E"), (17.3850, 78.4867))
        self.assertEqual(parse_coordinate_str("12.9716° N, 77.5946° E"), (12.9716, 77.5946))
        self.assertIsNone(parse_coordinate_str("Punjab, India"))

    def test_10_spatial_nearest_zone(self):
        """Test Euclidean spatial nearest-neighbor match for India coordinates"""
        from backend.app.services.weather_service import find_nearest_agricultural_zone
        # Coordinates near Ludhiana, Punjab (30.9, 75.85) should match Punjab
        zone_punjab = find_nearest_agricultural_zone(30.9, 75.85)
        self.assertEqual(zone_punjab['state'], 'Punjab')

        # Coordinates near Pune, Maharashtra (18.5, 73.8) should match Maharashtra
        zone_mh = find_nearest_agricultural_zone(18.5, 73.8)
        self.assertEqual(zone_mh['state'], 'Maharashtra')

if __name__ == '__main__':
    unittest.main()
