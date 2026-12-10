"""
Plant Disease Detection & Real-Time Computer Vision API Router
Provides real-time image diagnostic endpoints for Agro.
"""
import io
from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from backend.app.schemas import (
    DiseasePredictRequest,
    DiseasePredictionResponse
)
from backend.app.services.disease_service import DiseaseAnalyzer, DISEASE_CATALOG

router = APIRouter(prefix="/api/disease", tags=["Plant Disease Detection (PDD)"])

@router.post("/predict", response_model=DiseasePredictionResponse)
async def predict_disease(request: Request):
    """
    Real-Time Computer Vision Plant Leaf Analysis.
    Seamlessly accepts:
    1. application/json: { "image_base64": "data:image/jpeg;base64,...", "crop_hint": "tomato" }
    2. multipart/form-data: file=UploadFile, crop_hint="tomato"
    """
    try:
        content_type = request.headers.get("content-type", "").lower()
        
        if "application/json" in content_type:
            data = await request.json()
            image_b64 = data.get("image_base64")
            if not image_b64:
                raise HTTPException(status_code=400, detail="Missing 'image_base64' in JSON body.")
            hint = data.get("crop_hint", "auto")
            loc_data = data.get("location_data")
            img = DiseaseAnalyzer.load_image(image_b64)
            
        elif "multipart/form-data" in content_type:
            form = await request.form()
            file = form.get("file")
            if not file:
                raise HTTPException(status_code=400, detail="Missing 'file' in multipart form.")
            file_bytes = await file.read()
            if not file_bytes:
                raise HTTPException(status_code=400, detail="Uploaded file is empty.")
            hint = form.get("crop_hint", "auto")
            lat_str = form.get("latitude")
            lon_str = form.get("longitude")
            loc_data = {
                "latitude": float(lat_str),
                "longitude": float(lon_str),
                "location_name": form.get("location_name", "Field Inspection Point")
            } if lat_str and lon_str else None
            img = DiseaseAnalyzer.load_image(file_bytes)
            
        else:
            # Fallback attempt to parse JSON
            try:
                data = await request.json()
                image_b64 = data.get("image_base64")
                if not image_b64:
                    raise HTTPException(status_code=400, detail="Missing image data.")
                hint = data.get("crop_hint", "auto")
                loc_data = data.get("location_data")
                img = DiseaseAnalyzer.load_image(image_b64)
            except Exception:
                raise HTTPException(status_code=400, detail="Unsupported Content-Type. Please use application/json or multipart/form-data.")

        result = DiseaseAnalyzer.analyze_image(img, crop_hint=hint, location_data=loc_data)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Image analysis error: {str(e)}"
        )

@router.get("/samples")
def get_sample_leaf_catalog():
    """
    Returns curated demo leaf samples for instant 1-click test evaluations.
    """
    return DiseaseAnalyzer.get_sample_library()

@router.get("/sample-image/{disease_id}")
def get_synthetic_sample_image(disease_id: str):
    """
    Returns a rendered JPEG leaf image for the specified disease.
    """
    if disease_id not in DISEASE_CATALOG and disease_id != "healthy_leaf":
        raise HTTPException(status_code=404, detail=f"Sample '{disease_id}' not found.")
    
    img = DiseaseAnalyzer.generate_synthetic_leaf(disease_id)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return Response(content=buf.getvalue(), media_type="image/jpeg")

@router.get("/catalog")
def get_disease_catalog():
    """
    Returns the comprehensive plant pathology and agronomic remedy encyclopedia.
    """
    return {
        "total_diseases": len(DISEASE_CATALOG),
        "catalog": DISEASE_CATALOG
    }
