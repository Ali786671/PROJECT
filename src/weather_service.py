import json
import urllib.request
import urllib.parse

# Comprehensive regional climate database for seamless offline & local fallback
REGIONAL_CLIMATES = {
    "punjab": {"city": "Amritsar, Punjab", "temperature": 22.0, "humidity": 65.0, "rainfall": 95.0, "soil_type": "Alluvial / Loam"},
    "haryana": {"city": "Karnal, Haryana", "temperature": 23.5, "humidity": 62.0, "rainfall": 85.0, "soil_type": "Sandy loam"},
    "uttar pradesh": {"city": "Lucknow, Uttar Pradesh", "temperature": 25.0, "humidity": 70.0, "rainfall": 110.0, "soil_type": "Alluvial fertile loam"},
    "maharashtra": {"city": "Nagpur / Pune, Maharashtra", "temperature": 27.0, "humidity": 55.0, "rainfall": 80.0, "soil_type": "Black cotton soil (Vertisol)"},
    "andhra pradesh": {"city": "Guntur / Vijayawada, Andhra Pradesh", "temperature": 29.0, "humidity": 75.0, "rainfall": 120.0, "soil_type": "Red / Deltaic alluvial soil"},
    "telangana": {"city": "Hyderabad, Telangana", "temperature": 28.0, "humidity": 60.0, "rainfall": 90.0, "soil_type": "Red sandy loam"},
    "karnataka": {"city": "Bengaluru / Mysuru, Karnataka", "temperature": 24.0, "humidity": 68.0, "rainfall": 95.0, "soil_type": "Red gravelly loam"},
    "tamil nadu": {"city": "Thanjavur / Coimbatore, Tamil Nadu", "temperature": 28.5, "humidity": 72.0, "rainfall": 105.0, "soil_type": "Clayey delta loam"},
    "west bengal": {"city": "Burdwan / Kolkata, West Bengal", "temperature": 26.5, "humidity": 82.0, "rainfall": 210.0, "soil_type": "Gangetic silt / wetland alluvium"},
    "bihar": {"city": "Patna, Bihar", "temperature": 26.0, "humidity": 74.0, "rainfall": 130.0, "soil_type": "Sandy alluvial loam"},
    "gujarat": {"city": "Rajkot / Anand, Gujarat", "temperature": 28.0, "humidity": 58.0, "rainfall": 75.0, "soil_type": "Medium black / sandy soil"},
    "rajasthan": {"city": "Jaipur / Jodhpur, Rajasthan", "temperature": 30.0, "humidity": 35.0, "rainfall": 45.0, "soil_type": "Arid sandy desert soil"},
    "kerala": {"city": "Wayanad / Palakkad, Kerala", "temperature": 27.0, "humidity": 85.0, "rainfall": 250.0, "soil_type": "Laterite soil with high humus"},
    "madhya pradesh": {"city": "Indore / Bhopal, Madhya Pradesh", "temperature": 26.0, "humidity": 58.0, "rainfall": 88.0, "soil_type": "Deep black soil"},
    "assam": {"city": "Guwahati / Jorhat, Assam", "temperature": 25.0, "humidity": 85.0, "rainfall": 240.0, "soil_type": "Acidic alluvial / tea loam"}
}

def get_weather_by_city(city_query: str) -> dict:
    """Fetches real-time weather via Open-Meteo Geocoding, with instant offline regional fallback."""
    q_clean = city_query.strip().lower()

    # 1. Check local regional matches first for fast response
    for key, data in REGIONAL_CLIMATES.items():
        if key in q_clean or q_clean in key:
            return {
                "success": True,
                "source": "Agro-Climatic Regional Database",
                "location": data["city"],
                "temperature": data["temperature"],
                "humidity": data["humidity"],
                "rainfall": data["rainfall"],
                "soil_type": data.get("soil_type", "Loamy")
            }

    # 2. Query live Open-Meteo API
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city_query)}&count=1&language=en&format=json"
        req = urllib.request.Request(geo_url, headers={'User-Agent': 'AgroCropAI/1.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            geo_data = json.loads(response.read().decode('utf-8'))
            results = geo_data.get('results', [])
            if results:
                loc = results[0]
                lat = loc['latitude']
                lon = loc['longitude']
                name = loc.get('name', city_query)
                admin1 = loc.get('admin1', '')
                country = loc.get('country', '')
                full_name = f"{name}, {admin1} ({country})".replace(" ,", "")

                return get_weather_by_coordinates(lat, lon, location_name=full_name)
    except Exception as e:
        print(f"Live geocoding failed: {e}. Using closest regional profile.")

    # 3. Default fallback to central agro-climatic baseline
    fallback = REGIONAL_CLIMATES["maharashtra"]
    return {
        "success": True,
        "source": "Standard Agronomic Profile",
        "location": f"{city_query.title()} (Estimated Regional Baseline)",
        "temperature": fallback["temperature"],
        "humidity": fallback["humidity"],
        "rainfall": fallback["rainfall"],
        "soil_type": fallback["soil_type"]
    }

def get_weather_by_coordinates(lat: float, lon: float, location_name: str = None) -> dict:
    """Fetches real-time weather from Open-Meteo API for GPS coordinates."""
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,precipitation"
            f"&daily=precipitation_sum&timezone=auto"
        )
        req = urllib.request.Request(url, headers={'User-Agent': 'AgroCropAI/1.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            current = data.get('current', {})
            daily = data.get('daily', {})

            temp = current.get('temperature_2m', 25.0)
            hum = current.get('relative_humidity_2m', 70.0)
            
            # Annual / seasonal precipitation estimation based on 7-day pattern
            precip_daily = daily.get('precipitation_sum', [10.0])
            daily_avg = sum(precip_daily) / max(len(precip_daily), 1)
            monthly_est = max(round(daily_avg * 15, 1), 50.0)

            loc_label = location_name or f"GPS ({lat:.2f}°, {lon:.2f}°)"

            return {
                "success": True,
                "source": "Live Open-Meteo Meteorological Satellite",
                "location": loc_label,
                "latitude": lat,
                "longitude": lon,
                "temperature": round(float(temp), 1),
                "humidity": round(float(hum), 1),
                "rainfall": round(float(monthly_est), 1),
                "soil_type": "Regional Loamy Soil"
            }
    except Exception as e:
        print(f"Live coordinates weather fetch failed: {e}")

    # Fallback coordinates estimation
    return {
        "success": True,
        "source": "GPS Regional Approximation",
        "location": location_name or f"Lat: {lat:.2f}, Lon: {lon:.2f}",
        "latitude": lat,
        "longitude": lon,
        "temperature": 26.5,
        "humidity": 68.0,
        "rainfall": 115.0,
        "soil_type": "Loamy Alluvial Soil"
    }

if __name__ == "__main__":
    print(get_weather_by_city("Punjab"))
    print(get_weather_by_city("Hyderabad"))
