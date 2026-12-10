from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class SoilWeatherInput(BaseModel):
    N: float = Field(..., ge=0, le=300, description="Nitrogen content in soil (kg/ha)")
    P: float = Field(..., ge=0, le=250, description="Phosphorus content in soil (kg/ha)")
    K: float = Field(..., ge=0, le=300, description="Potassium content in soil (kg/ha)")
    ph: float = Field(..., ge=3.5, le=9.9, description="Soil pH value (3.5 - 9.9)")
    temperature: float = Field(..., ge=-10, le=55, description="Ambient temperature (°C)")
    humidity: float = Field(..., ge=10, le=100, description="Relative atmospheric humidity (%)")
    rainfall: float = Field(..., ge=0, le=2500, description="Seasonal average rainfall (mm)")
    location: Optional[str] = Field("General Agro-Zone", description="Detected or selected farm location")

class AlternativeCrop(BaseModel):
    crop: str
    confidence: float
    details: Dict[str, Any]

class SuitabilityParam(BaseModel):
    label: str
    unit: str
    actual: float
    ideal_min: Optional[float] = None
    ideal_max: Optional[float] = None
    ideal_mean: Optional[float] = None
    status: str
    flag: str

class SuitabilityAnalysis(BaseModel):
    parameters: Dict[str, Any]
    agronomic_advisory: List[str]

class PredictionResponse(BaseModel):
    inputs: Dict[str, Any]
    recommended_crop: str
    confidence: float
    crop_profile: Dict[str, Any]
    alternative_crops: List[AlternativeCrop]
    suitability_analysis: SuitabilityAnalysis
    location: Optional[str] = None

class WeatherResponse(BaseModel):
    success: bool
    source: str
    location: str
    temperature: float
    humidity: float
    rainfall: float
    soil_type: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy: Optional[float] = None
    altitude: Optional[float] = None
    district: Optional[str] = None
    state: Optional[str] = None
    agro_climatic_zone: Optional[str] = None
    gps_status: Optional[str] = None

class FertilizerCalcInput(BaseModel):
    crop: str = Field(..., description="Target crop ID (e.g. rice, maize)")
    area: float = Field(..., gt=0, description="Land area")
    unit: str = Field("acre", description="Area unit ('acre' or 'hectare')")
    N_current: float = Field(..., ge=0)
    P_current: float = Field(..., ge=0)
    K_current: float = Field(..., ge=0)

class FertilizerCalcResponse(BaseModel):
    crop: str
    area: float
    unit: str
    urea_kg: float
    dap_kg: float
    mop_kg: float
    summary: str

class LoginRequest(BaseModel):
    name: Optional[str] = Field("Ramesh Kumar", description="Farmer / User Name")
    email: str = Field(..., description="Farmer email or username")
    password: str = Field(..., min_length=4, description="User password")

class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, description="Full Name")
    email: str = Field(..., description="Email address")
    password: str = Field(..., min_length=4, description="Password")
    farm_location: Optional[str] = Field("Amritsar, Punjab", description="Primary Farm Location")

class UserProfile(BaseModel):
    id: int
    name: str
    email: str
    farm_location: str

class AuthResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    user: Optional[UserProfile] = None
    message: Optional[str] = None

class DiseasePredictRequest(BaseModel):
    image_base64: Optional[str] = Field(None, description="Base64 encoded plant leaf image string or data URL")
    crop_hint: Optional[str] = Field("auto", description="Optional crop hint (e.g. rice, tomato, potato, cotton, maize, auto)")
    location_data: Optional[Dict[str, Any]] = Field(None, description="Live GPS coordinates and farm locality")

class DiseaseMatch(BaseModel):
    disease_id: str
    name: str
    crop: str
    confidence: float

class DiseasePredictionResponse(BaseModel):
    success: bool
    is_healthy: bool
    disease_id: str
    disease_name: str
    scientific_name: Optional[str] = None
    crop_affected: str
    pathogen_type: str
    confidence: float
    severity: str
    affected_area_pct: float
    green_tissue_pct: float
    symptoms: List[str]
    causes: List[str]
    organic_remedies: List[str]
    chemical_remedies: List[str]
    preventive_measures: List[str]
    top_matches: List[DiseaseMatch]
    annotated_image: Optional[str] = None
    tissue_composition: Optional[Dict[str, float]] = None
    spectral_histogram: Optional[Dict[str, Any]] = None
    lifecycle_stage: Optional[Dict[str, Any]] = None
    decision_matrix: Optional[Dict[str, Any]] = None
    location_tag: Optional[Dict[str, Any]] = None
    processed_timestamp: str
