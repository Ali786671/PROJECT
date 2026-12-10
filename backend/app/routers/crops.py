import os
import json
from fastapi import APIRouter
from backend.app.services.ml_service import CROP_DESCRIPTIONS
from backend.app.config import PROFILES_PATH

router = APIRouter(prefix="/api", tags=["Crop Catalog"])

@router.get("/crops")
def list_crops():
    """
    List all 50 supported agricultural crops with their growth profiles and benchmarks.
    """
    profiles = {}
    if os.path.exists(PROFILES_PATH):
        with open(PROFILES_PATH, "r") as f:
            profiles = json.load(f)

    result = []
    for crop_id, desc in CROP_DESCRIPTIONS.items():
        result.append({
            "id": crop_id,
            "name": crop_id.title(),
            "profile": desc,
            "benchmark_ranges": profiles.get(crop_id, {})
        })
    return {"total": len(result), "crops": result}
