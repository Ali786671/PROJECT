CROPS_SAMPLE = [
    "rice", "maize", "chickpea", "cotton", "banana",
    "wheat", "apple", "mango", "tomato", "potato",
    "onion", "chilli", "turmeric", "soybean", "groundnut",
    "sunflower", "mustard", "coffee", "tea", "coconut",
]

CATEGORIES = ["All", "Cereal", "Pulse", "Fruit", "Cash Crop", "Vegetable", "Spice", "Oilseed"]

SOIL_PRESETS = ["rice", "chickpea", "cotton", "banana"]

SOIL_FIELD_BOUNDS = [
    ("n_val", [0, 50, 140, 300], [-1, 301]),
    ("p_val", [0, 48, 120, 250], [-2, 251]),
    ("k_val", [0, 40, 200, 300], [-1, 305]),
    ("ph_val", [3.5, 6.4, 7.2, 9.9], [3.2, 10.2]),
    ("temp_val", [-10, 24.5, 38, 55], [-11, 56]),
    ("humidity_val", [10, 75, 95, 100], [9, 101]),
    ("rainfall_val", [0, 240, 1200, 2500], [-1, 2501]),
]
