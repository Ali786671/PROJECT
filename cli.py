import os
import sys
import argparse

# Ensure UTF-8 output encoding for Windows command line
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Ensure local package imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from advisor import CropAdvisor, CROP_DESCRIPTIONS
from train import train_crop_model, MODEL_PATH
from weather_service import get_weather_by_city

PRESETS = {
    "1": {
        "name": "High Rainfall Wetland (e.g., Rice / Jute basin)",
        "data": {'N': 85.0, 'P': 48.0, 'K': 40.0, 'temperature': 24.5, 'humidity': 82.0, 'ph': 6.4, 'rainfall': 240.0}
    },
    "2": {
        "name": "Semi-Arid Dryland (e.g., Chickpea / Mothbeans)",
        "data": {'N': 35.0, 'P': 65.0, 'K': 80.0, 'temperature': 19.5, 'humidity': 17.5, 'ph': 6.8, 'rainfall': 75.0}
    },
    "3": {
        "name": "Warm Humid Belt (e.g., Cotton / Maize / Fruit)",
        "data": {'N': 115.0, 'P': 50.0, 'K': 20.0, 'temperature': 25.0, 'humidity': 79.0, 'ph': 6.8, 'rainfall': 85.0}
    },
    "4": {
        "name": "Tropical Coastal Orchard (e.g., Coconut / Banana)",
        "data": {'N': 105.0, 'P': 82.0, 'K': 50.0, 'temperature': 27.5, 'humidity': 81.0, 'ph': 6.1, 'rainfall': 110.0}
    }
}

def print_banner():
    print("=" * 70)
    print("        🌱 AI-BASED CROP RECOMMENDATION & ADVISORY SYSTEM 🌱        ")
    print("=" * 70)

def prompt_float(prompt_text, default_val=None, min_val=0.0, max_val=1000.0):
    while True:
        suffix = f" [default: {default_val}]: " if default_val is not None else ": "
        raw = input(f"{prompt_text}{suffix}").strip()
        if not raw and default_val is not None:
            return float(default_val)
        try:
            val = float(raw)
            if min_val <= val <= max_val:
                return val
            print(f"  ⚠️  Please enter a value between {min_val} and {max_val}.")
        except ValueError:
            print("  ⚠️  Invalid number. Please try again.")

def run_interactive():
    print_banner()
    if not os.path.exists(MODEL_PATH):
        print("\n[!] Trained model not found. Initializing automatic training pipeline...")
        train_crop_model()

    advisor = CropAdvisor()

    print("\nSelect Input Method:")
    print("  [1] Enter custom soil and weather data manually")
    print("  [2] Select a pre-configured agro-climatic preset")
    print("  [3] Auto-fetch weather by Location / City")
    choice = input("\nEnter choice (1, 2, or 3) [default: 1]: ").strip() or "1"

    data = {}
    if choice == "3":
        city_in = input("\nEnter city or state name (e.g. Punjab, Maharashtra, Andhra Pradesh): ").strip() or "Punjab"
        w = get_weather_by_city(city_in)
        print(f"  ✓ Location: {w['location']}")
        print(f"  ✓ Auto-Fetched Weather: Temp: {w['temperature']}°C | Humidity: {w['humidity']}% | Rainfall: {w['rainfall']}mm")
        print("\n--- Enter Soil Nutrients for this Land ---")
        data['N'] = prompt_float("1. Nitrogen in soil (N, kg/ha)", default_val=80.0, min_val=0.0, max_val=300.0)
        data['P'] = prompt_float("2. Phosphorus in soil (P, kg/ha)", default_val=45.0, min_val=0.0, max_val=200.0)
        data['K'] = prompt_float("3. Potassium in soil (K, kg/ha)", default_val=40.0, min_val=0.0, max_val=300.0)
        data['ph'] = prompt_float("4. Soil pH level (0 - 14)", default_val=6.5, min_val=3.0, max_val=10.0)
        data['temperature'] = w['temperature']
        data['humidity'] = w['humidity']
        data['rainfall'] = w['rainfall']
    elif choice == "2":
        print("\nAvailable Agro-Climatic Presets:")
        for k, v in PRESETS.items():
            print(f"  [{k}] {v['name']}")
        p_choice = input("\nSelect preset (1-4) [default: 1]: ").strip() or "1"
        selected = PRESETS.get(p_choice, PRESETS["1"])
        print(f"\nLoaded preset: {selected['name']}")
        data = selected['data']
    else:
        print("\n--- Step 1: Enter Soil & Weather Data ---")
        data['N'] = prompt_float("1. Nitrogen in soil (N, kg/ha)", default_val=90.0, min_val=0.0, max_val=300.0)
        data['P'] = prompt_float("2. Phosphorus in soil (P, kg/ha)", default_val=42.0, min_val=0.0, max_val=200.0)
        data['K'] = prompt_float("3. Potassium in soil (K, kg/ha)", default_val=43.0, min_val=0.0, max_val=300.0)
        data['ph'] = prompt_float("4. Soil pH level (0 - 14)", default_val=6.5, min_val=3.0, max_val=10.0)
        data['temperature'] = prompt_float("5. Temperature (°C)", default_val=25.0, min_val=-10.0, max_val=60.0)
        data['humidity'] = prompt_float("6. Relative Humidity (%)", default_val=80.0, min_val=0.0, max_val=100.0)
        data['rainfall'] = prompt_float("7. Average Rainfall (mm)", default_val=200.0, min_val=0.0, max_val=2000.0)

    display_results(advisor, data)

def display_results(advisor: CropAdvisor, data: dict):
    print("\n" + "=" * 70)
    print("                    ANALYSIS & CROP SUGGESTIONS                     ")
    print("=" * 70)

    result = advisor.predict(data, top_k=3)
    rec_crop = result['recommended_crop']
    conf = result['confidence']
    profile = result['crop_profile']

    print(f"\n🏆 PRIMARY RECOMMENDED CROP: {rec_crop.upper()} (Confidence: {conf}%)")
    print("-" * 70)
    print(f"  • Best Sowing Season : {profile.get('season', 'N/A')}")
    print(f"  • Water Requirement  : {profile.get('water', 'N/A')}")
    print(f"  • Growth Duration    : {profile.get('duration', 'N/A')}")
    print(f"  • Optimal Soil Type  : {profile.get('soil', 'N/A')}")

    print("\n🌿 ALTERNATIVE VIABLE CROPS:")
    for i, alt in enumerate(result['alternative_crops'], start=2):
        print(f"  #{i}. {alt['crop']:<15} | Confidence: {alt['confidence']}% (Season: {alt['details'].get('season', 'N/A')})")

    print("\n📊 SOIL & WEATHER SUITABILITY BREAKDOWN (vs. Ideal Range for " + rec_crop + "):")
    print("-" * 70)
    print(f"{'Parameter':<18} | {'Actual':<10} | {'Ideal Min-Max':<15} | {'Status'}")
    print("-" * 70)

    params = result['suitability_analysis']['parameters']
    for p_key, p_info in params.items():
        actual_str = f"{p_info['actual']} {p_info['unit']}"
        ideal_str = f"{p_info.get('ideal_min', '-')} - {p_info.get('ideal_max', '-')} {p_info['unit']}"
        status = p_info['status']
        print(f"{p_info['label']:<18} | {actual_str:<10} | {ideal_str:<15} | {status}")

    print("-" * 70)
    print("\n💡 ACTIONABLE AGRONOMIC ADVICE:")
    for tip in result['suitability_analysis']['agronomic_advisory']:
        print(f"  ✓ {tip}")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI-Based Crop Suggestion System")
    parser.add_argument("--N", type=float, help="Nitrogen in soil (kg/ha)")
    parser.add_argument("--P", type=float, help="Phosphorus in soil (kg/ha)")
    parser.add_argument("--K", type=float, help="Potassium in soil (kg/ha)")
    parser.add_argument("--ph", type=float, help="Soil pH (0-14)")
    parser.add_argument("--temp", type=float, help="Temperature in °C")
    parser.add_argument("--humidity", type=float, help="Relative humidity in %")
    parser.add_argument("--rain", type=float, help="Rainfall in mm")
    parser.add_argument("--city", "--location", type=str, help="City or state to auto-fetch weather data")

    args = parser.parse_args()

    # If city is supplied, auto-fill weather parameters if not explicitly provided
    if args.city:
        w = get_weather_by_city(args.city)
        if args.temp is None: args.temp = w['temperature']
        if args.humidity is None: args.humidity = w['humidity']
        if args.rain is None: args.rain = w['rainfall']
        print(f"📍 Location '{w['location']}': Temp={args.temp}°C, Humidity={args.humidity}%, Rain={args.rain}mm")

    if all(v is not None for v in [args.N, args.P, args.K, args.ph, args.temp, args.humidity, args.rain]):
        if not os.path.exists(MODEL_PATH):
            train_crop_model()
        adv = CropAdvisor()
        inp_data = {
            'N': args.N, 'P': args.P, 'K': args.K,
            'temperature': args.temp, 'humidity': args.humidity,
            'ph': args.ph, 'rainfall': args.rain
        }
        display_results(adv, inp_data)
    else:
        run_interactive()
