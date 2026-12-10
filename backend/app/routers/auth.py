from fastapi import APIRouter, HTTPException
from backend.app.schemas import LoginRequest, RegisterRequest, AuthResponse
from backend.app.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/api/auth", tags=["User Authentication"])

@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest):
    """
    Authenticate farmer with name, email and password.
    """
    res = authenticate_user(email=payload.email, password=payload.password, name=payload.name)
    if not res["success"]:
        raise HTTPException(status_code=401, detail=res["message"])
    return res

@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest):
    """
    Register a new farmer account with farm location.
    """
    res = register_user(
        name=payload.name,
        email=payload.email,
        password=payload.password,
        farm_location=payload.farm_location
    )
    if not res["success"]:
        raise HTTPException(status_code=400, detail=res["message"])
    return res

@router.get("/demo")
def get_demo_account():
    """
    Returns pre-configured demo farmer account credentials for quick evaluation.
    """
    return {
        "email": "farmer@agro.ai",
        "password": "farmer123",
        "name": "Ramesh Kumar",
        "farm_location": "Amritsar, Punjab"
    }
