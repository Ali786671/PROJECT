import os
import sys
import json
import streamlit as st
import pandas as pd

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from advisor import CropAdvisor, CROP_DESCRIPTIONS
from train import train_crop_model, MODEL_PATH, METADATA_PATH
from fetch_data import download_or_generate_dataset
from weather_service import get_weather_by_city, REGIONAL_CLIMATES

st.set_page_config(
    page_title="AI Crop Suggestion System",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #2e7d32;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #555;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #f1f8e9;
        border-radius: 10px;
        padding: 1.2rem;
        border-left: 5px solid #4caf50;
        margin-bottom: 1rem;
    }
    .recommendation-banner {
        background: linear-gradient(135deg, #2e7d32 0%, #43a047 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
    }
    .stProgress > div > div > div > div {
        background-color: #2e7d32;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_advisor():
    if not os.path.exists(MODEL_PATH):
        with st.spinner("Training Random Forest model for the first time..."):
            train_crop_model()
    return CropAdvisor()

advisor = get_advisor()

# Sidebar: Metadata & Presets
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=600&q=80", use_container_width=True)
    st.title("🌾 Agro-AI Settings")

    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH, "r") as f:
            meta = json.load(f)
        st.markdown(f"**Model:** `{meta.get('model_type', 'Random Forest')}`")
        st.markdown(f"**Test Accuracy:** `{meta.get('test_accuracy', 0.99) * 100:.1f}%`")
        st.markdown(f"**Cross-Validation:** `{meta.get('cv_accuracy_mean', 0.99) * 100:.1f}%`")
        st.markdown(f"**Supported Crops:** `{len(meta.get('classes', []))}`")

    st.markdown("---")
    st.subheader("📍 Location & Climate Sync")
    selected_region = st.selectbox(
        "Select Agricultural Region:",
        ["Manual / Custom", "Punjab", "Maharashtra", "Andhra Pradesh", "Telangana", "West Bengal", "Karnataka", "Tamil Nadu", "Gujarat", "Rajasthan", "Kerala", "Uttar Pradesh", "Bihar", "Assam"]
    )

    st.subheader("📋 Quick Presets")
    preset_choice = st.selectbox(
        "Load typical field conditions:",
        ["Custom Input", "Rice Paddy (Wetland)", "Chickpea / Pulse (Dryland)", "Cotton / Cash Crop", "Banana / Tropical Orchard"]
    )

    if st.button("🔄 Retrain ML Model"):
        with st.spinner("Retraining model on latest dataset..."):
            train_crop_model()
            st.cache_resource.clear()
            st.success("Model retrained successfully!")
            st.rerun()

# Default values based on preset
default_vals = {
    'N': 90.0, 'P': 42.0, 'K': 43.0, 'ph': 6.5,
    'temp': 25.0, 'humidity': 80.0, 'rain': 202.0
}
if preset_choice == "Rice Paddy (Wetland)":
    default_vals = {'N': 85.0, 'P': 48.0, 'K': 40.0, 'ph': 6.4, 'temp': 24.5, 'humidity': 82.0, 'rain': 240.0}
elif preset_choice == "Chickpea / Pulse (Dryland)":
    default_vals = {'N': 35.0, 'P': 65.0, 'K': 80.0, 'ph': 6.8, 'temp': 19.5, 'humidity': 17.5, 'rain': 75.0}
elif preset_choice == "Cotton / Cash Crop":
    default_vals = {'N': 118.0, 'P': 46.0, 'K': 20.0, 'ph': 6.8, 'temp': 24.0, 'humidity': 80.0, 'rain': 80.0}
elif preset_choice == "Banana / Tropical Orchard":
    default_vals = {'N': 105.0, 'P': 82.0, 'K': 50.0, 'ph': 6.1, 'temp': 27.5, 'humidity': 81.0, 'rain': 110.0}

st.markdown('<div class="main-header">🌱 AI-Based Crop Suggestion & Soil Advisor</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Optimize agricultural yields by predicting the best suited crops based on soil nutrients and climatic parameters.</div>', unsafe_allow_html=True)

# Step 1: Input Form
with st.form("crop_input_form"):
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🧪 Soil Nutrient Data")
        n_val = st.number_input("Nitrogen (N) [kg/ha]", min_value=0.0, max_value=300.0, value=float(default_vals['N']), step=1.0, help="Nitrogen ratio in soil (promotes vegetative leaf growth)")
        p_val = st.number_input("Phosphorus (P) [kg/ha]", min_value=0.0, max_value=250.0, value=float(default_vals['P']), step=1.0, help="Phosphorus ratio in soil (supports root formation and flowering)")
        k_val = st.number_input("Potassium (K) [kg/ha]", min_value=0.0, max_value=300.0, value=float(default_vals['K']), step=1.0, help="Potassium ratio in soil (regulates water and immunity)")
        ph_val = st.slider("Soil pH Level", min_value=3.5, max_value=9.9, value=float(default_vals['ph']), step=0.1, help="Acidity/alkalinity of the soil (6.0 - 7.5 is ideal for most crops)")

    with col2:
        st.subheader("🌦️ Weather & Climate Data")
        temp_val = st.number_input("Temperature (°C)", min_value=-5.0, max_value=55.0, value=float(default_vals['temp']), step=0.5, help="Ambient average temperature")
        humidity_val = st.slider("Relative Humidity (%)", min_value=10.0, max_value=100.0, value=float(default_vals['humidity']), step=1.0, help="Relative atmospheric humidity")
        rain_val = st.number_input("Rainfall (mm)", min_value=0.0, max_value=2500.0, value=float(default_vals['rain']), step=5.0, help="Average seasonal rainfall")

    submit_button = st.form_submit_button("🌾 Generate AI Crop Recommendations", use_container_width=True)

if submit_button or preset_choice != "Custom Input":
    input_data = {
        'N': n_val, 'P': p_val, 'K': k_val,
        'ph': ph_val, 'temperature': temp_val,
        'humidity': humidity_val, 'rainfall': rain_val
    }

    result = advisor.predict(input_data, top_k=3)
    rec_crop = result['recommended_crop']
    conf = result['confidence']
    crop_info = result['crop_profile']

    st.markdown("---")

    # Step 4: Display Recommendations
    st.markdown(f"""
    <div class="recommendation-banner">
        <h2 style='margin:0; color:white;'>🏆 Recommended Crop: {rec_crop}</h2>
        <p style='margin:4px 0 0 0; font-size:1.15rem; color:#e8f5e9;'>AI Confidence Match: <b>{conf}%</b></p>
    </div>
    """, unsafe_allow_html=True)

    # Agronomic Profile Metrics
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Sowing Season", crop_info.get('season', 'Standard Season'))
    with m2:
        st.metric("Water Demand", crop_info.get('water', 'Moderate'))
    with m3:
        st.metric("Maturity Duration", crop_info.get('duration', '90-120 days'))
    with m4:
        st.metric("Optimal Soil Type", crop_info.get('soil', 'Loamy'))

    # Alternative Crops & Probabilities
    st.subheader("🌿 Alternative Viable Crops")
    alt_cols = st.columns(len(result['alternative_crops']))
    for i, (col, alt) in enumerate(zip(alt_cols, result['alternative_crops']), start=2):
        with col:
            st.markdown(f"**#{i}. {alt['crop']}**")
            st.progress(alt['confidence'] / 100.0)
            st.caption(f"Match Score: **{alt['confidence']}%** | Season: {alt['details'].get('season', 'N/A')}")

    # Interactive Graphs
    g_col1, g_col2 = st.columns(2)
    with g_col1:
        st.subheader("📈 Crop Match Probability Graph")
        chart_crops = [rec_crop] + [alt['crop'] for alt in result['alternative_crops']]
        chart_confs = [conf] + [alt['confidence'] for alt in result['alternative_crops']]
        prob_df = pd.DataFrame({'Crop': chart_crops, 'Match Confidence (%)': chart_confs}).set_index('Crop')
        st.bar_chart(prob_df, color="#2e7d32")

    with g_col2:
        st.subheader(f"🧪 Soil Nutrients vs Ideal for {rec_crop}")
        nut_params = result['suitability_analysis']['parameters']
        nut_df = pd.DataFrame({
            'Nutrient': ['Nitrogen (N)', 'Phosphorus (P)', 'Potassium (K)'],
            'Your Field (kg/ha)': [float(input_data['N']), float(input_data['P']), float(input_data['K'])],
            f'Optimal Benchmark': [nut_params['N'].get('ideal_mean', 0), nut_params['P'].get('ideal_mean', 0), nut_params['K'].get('ideal_mean', 0)]
        }).set_index('Nutrient')
        st.bar_chart(nut_df)

    # Step 4 Suitability Analysis Table
    st.subheader(f"📊 Soil & Climate Suitability Analysis (for {rec_crop})")
    params = result['suitability_analysis']['parameters']

    table_data = []
    for k, p in params.items():
        table_data.append({
            "Parameter": p['label'],
            "Your Field Value": f"{p['actual']} {p['unit']}",
            "Ideal Benchmark": f"{p.get('ideal_min', '-')} - {p.get('ideal_max', '-')} {p['unit']}",
            "Status": "✅ " + p['status'] if p['status'] == 'Optimal' else "⚠️ " + p['status']
        })

    st.dataframe(pd.DataFrame(table_data), use_container_width=True)

    # Actionable Advisory
    st.subheader("💡 Actionable Agronomic Advisory & Fertilizer Remedies")
    for tip in result['suitability_analysis']['agronomic_advisory']:
        if "Lime" in tip or "Gypsum" in tip or "Urea" in tip or "DAP" in tip or "MOP" in tip:
            st.warning(f"**Fertilizer / Amendment:** {tip}")
        else:
            st.info(f"**General Tip:** {tip}")
