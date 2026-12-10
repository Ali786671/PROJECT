from fastapi import APIRouter
from backend.app.schemas import FertilizerCalcInput, FertilizerCalcResponse
from backend.app.services.fert_service import calculate_fertilizer_dosages

router = APIRouter(prefix="/api/fertilizer", tags=["Fertilizer Calculator"])

@router.post("/calculate", response_model=FertilizerCalcResponse)
def calculate_fertilizer(payload: FertilizerCalcInput):
    """
    Calculate required commercial fertilizer quantities (Urea, DAP, MOP) based on soil deficit.
    """
    return calculate_fertilizer_dosages(
        crop_id=payload.crop,
        area=payload.area,
        unit=payload.unit,
        current_n=payload.N_current,
        current_p=payload.P_current,
        current_k=payload.K_current
    )
