import os
import sys
import uvicorn

# Enable UTF-8 encoding on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.routers import predict, weather, crops, fertilizer, analytics, auth, disease
from backend.app.config import FRONTEND_DIR

app = FastAPI(
    title="Agro • Precision Crop Suggestion & Plant Disease Detection API",
    description="Machine Learning & Real-Time Computer Vision REST API for agricultural crop recommendations, real-time leaf image diagnosis, and fertilizer optimization.",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(auth.router)
app.include_router(predict.router)
app.include_router(disease.router)
app.include_router(weather.router)
app.include_router(crops.router)
app.include_router(fertilizer.router)
app.include_router(analytics.router)

@app.get("/api/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "Agro Precision Agriculture API", "version": "2.1.0"}

# Mount frontend directory to serve UI at root /
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

def run(host: str = "0.0.0.0", port: int = 8000):
    print(f"🚀 Agro Backend API running at http://{host}:{port}")
    print(f"📚 Interactive Swagger Docs available at http://localhost:{port}/docs")
    print(f"🌾 Frontend available at http://localhost:{port}/")
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run(port=port)
