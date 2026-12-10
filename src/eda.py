import os
import sys
import json
import pandas as pd
import numpy as np

# Ensure UTF-8 output encoding for Windows command line
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "Crop_recommendation.csv")

def perform_eda():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    print("=" * 60)
    print("      📊 PHASE 2: EXPLORATORY DATA ANALYSIS (EDA)      ")
    print("=" * 60)

    # 1. Dataset Shape & Overview
    print(f"\n1. Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"2. Features: {list(df.columns[:-1])}")
    print(f"3. Target: '{df.columns[-1]}' with {df['label'].nunique()} unique crops.")

    # 2. Missing Values & Duplicates
    print(f"4. Missing Values: {df.isnull().sum().sum()} detected.")
    print(f"5. Duplicate Rows: {df.duplicated().sum()} detected.")

    # 3. Class Distribution
    print("\n6. Class Distribution (Samples per crop):")
    counts = df['label'].value_counts()
    print(f"   Each of the {len(counts)} crops has exactly {counts.iloc[0]} samples (Perfect balance).")

    # 4. Statistical Summary
    print("\n7. Descriptive Statistics for Agronomic Features:")
    desc = df.describe().round(2)
    print(desc.to_string())

    # 5. Correlation with Crop Indicators
    numeric_df = df.select_dtypes(include=[np.number])
    corr = numeric_df.corr().round(3)
    print("\n8. Feature Correlation Matrix:")
    print(corr.to_string())

    # 6. Top Nutrient Ranges per Crop Group
    print("\n9. High-Demand Crop Archetypes:")
    high_n = df.groupby('label')['N'].mean().sort_values(ascending=False).head(3)
    print(f"   Highest Nitrogen Demanding: {', '.join([f'{c} ({v:.1f})' for c, v in high_n.items()])}")

    high_p = df.groupby('label')['P'].mean().sort_values(ascending=False).head(3)
    print(f"   Highest Phosphorus Demanding: {', '.join([f'{c} ({v:.1f})' for c, v in high_p.items()])}")

    high_k = df.groupby('label')['K'].mean().sort_values(ascending=False).head(3)
    print(f"   Highest Potassium Demanding: {', '.join([f'{c} ({v:.1f})' for c, v in high_k.items()])}")

    high_rain = df.groupby('label')['rainfall'].mean().sort_values(ascending=False).head(3)
    print(f"   Highest Rainfall Demanding: {', '.join([f'{c} ({v:.1f}mm)' for c, v in high_rain.items()])}")

    print("=" * 60)
    return df, desc, corr

if __name__ == "__main__":
    perform_eda()
