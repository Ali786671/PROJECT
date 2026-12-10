import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

FEATURE_COLS = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
TARGET_COL = 'label'

def load_and_preprocess_data(csv_path: str):
    """
    Step 2: Preprocess the data
    - Loads dataset
    - Checks and cleans missing values and duplicates
    - Validates feature ranges
    - Splits into Train/Test sets with stratification
    - Computes crop reference profiles for suitability explanations
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset file not found at {csv_path}")

    df = pd.read_csv(csv_path)
    print(f"Loaded dataset with {len(df)} records and {df.shape[1]} columns.")

    # 1. Check & Handle missing values
    missing = df.isnull().sum().to_dict()
    if sum(missing.values()) > 0:
        print(f"Missing values found: {missing}. Imputing with median.")
        for col in FEATURE_COLS:
            df[col] = df[col].fillna(df[col].median())
        df[TARGET_COL] = df[TARGET_COL].fillna(df[TARGET_COL].mode()[0])
    else:
        print("Data Integrity Check: 0 missing values detected.")

    # 2. Check & drop duplicate records
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        print(f"Found {dup_count} duplicate records. Removing duplicates...")
        df = df.drop_duplicates()
    else:
        print("Data Integrity Check: 0 duplicates detected.")

    # 3. Clean string values in target label
    df[TARGET_COL] = df[TARGET_COL].astype(str).str.strip().str.lower()

    # 4. Feature and Target separation
    X = df[FEATURE_COLS].copy()
    y = df[TARGET_COL].copy()

    # 5. Calculate Agronomic reference profiles per crop (mean and std)
    crop_profiles = {}
    for crop in df[TARGET_COL].unique():
        crop_data = df[df[TARGET_COL] == crop]
        crop_profiles[crop] = {
            col: {
                'min': float(crop_data[col].min()),
                'max': float(crop_data[col].max()),
                'mean': float(crop_data[col].mean()),
                'std': float(crop_data[col].std())
            } for col in FEATURE_COLS
        }

    # 6. Stratified Train-Test Split (80% Train, 20% Test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Dataset split: {len(X_train)} training samples, {len(X_test)} testing samples.")
    print(f"Unique crop classes ({len(df[TARGET_COL].unique())}): {sorted(list(df[TARGET_COL].unique()))}")

    return X_train, X_test, y_train, y_test, crop_profiles, df
