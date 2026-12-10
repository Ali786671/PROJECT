import os
import json
from fastapi import APIRouter
from backend.app.config import METADATA_PATH, BENCHMARK_PATH

router = APIRouter(prefix="/api/analytics", tags=["Model Analytics"])

@router.get("/")
def get_analytics():
    """
    Retrieve model metadata, multi-model benchmarks, and feature importances.
    """
    metadata = {}
    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH, "r") as f:
            metadata = json.load(f)

    benchmarks = []
    if os.path.exists(BENCHMARK_PATH):
        with open(BENCHMARK_PATH, "r") as f:
            benchmarks = json.load(f)

    return {
        "production_model": metadata,
        "comparative_benchmarks": benchmarks
    }
