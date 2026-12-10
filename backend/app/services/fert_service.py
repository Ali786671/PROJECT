# Fertilizer Dosage Stoichiometry Calculation Engine
CROP_IDEALS = {
    'rice': {'N': 80, 'P': 48, 'K': 40},
    'maize': {'N': 78, 'P': 48, 'K': 20},
    'chickpea': {'N': 40, 'P': 67, 'K': 80},
    'kidneybeans': {'N': 21, 'P': 67, 'K': 20},
    'pigeonpeas': {'N': 21, 'P': 67, 'K': 20},
    'mothbeans': {'N': 21, 'P': 48, 'K': 20},
    'mungbean': {'N': 21, 'P': 48, 'K': 20},
    'blackgram': {'N': 40, 'P': 67, 'K': 20},
    'lentil': {'N': 19, 'P': 68, 'K': 19},
    'pomegranate': {'N': 19, 'P': 19, 'K': 40},
    'banana': {'N': 100, 'P': 82, 'K': 50},
    'mango': {'N': 20, 'P': 27, 'K': 30},
    'grapes': {'N': 23, 'P': 132, 'K': 200},
    'watermelon': {'N': 99, 'P': 17, 'K': 50},
    'muskmelon': {'N': 100, 'P': 18, 'K': 50},
    'apple': {'N': 21, 'P': 134, 'K': 200},
    'orange': {'N': 20, 'P': 17, 'K': 10},
    'papaya': {'N': 50, 'P': 59, 'K': 50},
    'coconut': {'N': 22, 'P': 17, 'K': 30},
    'cotton': {'N': 118, 'P': 46, 'K': 20},
    'jute': {'N': 78, 'P': 46, 'K': 40},
    'coffee': {'N': 101, 'P': 29, 'K': 30}
}

def calculate_fertilizer_dosages(crop_id: str, area: float, unit: str, current_n: float, current_p: float, current_k: float) -> dict:
    crop_clean = crop_id.strip().lower()
    ideal = CROP_IDEALS.get(crop_clean, {'N': 80, 'P': 50, 'K': 40})

    factor = 0.4047 if unit.lower() == 'acre' else 1.0
    effective_ha = area * factor

    def_n = max(0.0, ideal['N'] - current_n)
    def_p = max(0.0, ideal['P'] - current_p)
    def_k = max(0.0, ideal['K'] - current_k)

    # DAP (18% N, 46% P2O5)
    dap_kg = round((def_p / 0.46) * effective_ha, 1)
    
    # N contribution from applied DAP
    n_from_dap = dap_kg * 0.18
    remaining_n = max(0.0, (def_n * effective_ha) - n_from_dap)

    # Urea (46% N)
    urea_kg = round(remaining_n / 0.46, 1)

    # MOP (60% K2O)
    mop_kg = round((def_k / 0.60) * effective_ha, 1)

    summary = (
        f"For {area} {unit} of {crop_id.title()}: Apply {urea_kg} kg Urea, "
        f"{dap_kg} kg DAP, and {mop_kg} kg MOP to balance soil nutrient gaps."
    )

    return {
        "crop": crop_id.title(),
        "area": area,
        "unit": unit,
        "urea_kg": urea_kg,
        "dap_kg": dap_kg,
        "mop_kg": mop_kg,
        "summary": summary
    }
