from fastapi import APIRouter, HTTPException
from backend.app.schemas import SoilWeatherInput, PredictionResponse
from backend.app.services.ml_service import ml_service

router = APIRouter(prefix="/api", tags=["Crop Prediction"])

@router.post("/predict", response_model=PredictionResponse)
def predict_crop(payload: SoilWeatherInput):
    """
    Predict optimal crop and alternative candidates based on 7 soil and climate inputs.
    """
    try:
        inputs_dict = payload.model_dump()
        result = ml_service.predict_crops(inputs_dict, top_k=3)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
