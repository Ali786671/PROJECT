import re
from typing import Optional
from fastapi import APIRouter, Query, Request
from backend.app.schemas import WeatherResponse
from backend.app.services.weather_service import (
    fetch_weather_by_city,
    fetch_weather_by_coordinates,
    detect_weather_by_ip
)

router = APIRouter(prefix="/api", tags=["Weather & Location"])

COORD_REGEX = re.compile(r'^\s*([+-]?\d+(?:\.\d+)?)\s*°?\s*([NSns])?[,\s/]+\s*([+-]?\d+(?:\.\d+)?)\s*°?\s*([EWew])?\s*$', re.UNICODE)

def parse_coordinate_str(text: str) -> Optional[tuple[float, float]]:
    if not text:
        return None
    m = COORD_REGEX.match(text.strip())
    if m:
        try:
            lat = float(m.group(1))
            if m.group(2) and m.group(2).upper() == 'S':
                lat = -abs(lat)
            lon = float(m.group(3))
            if m.group(4) and m.group(4).upper() == 'W':
                lon = -abs(lon)
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon
        except ValueError:
            return None
    return None

@router.get("/weather", response_model=WeatherResponse)
def get_weather(
    city: Optional[str] = Query(None, description="City or district name (e.g. Punjab, Pune, Guntur) or 'lat, lon'"),
    lat: Optional[float] = Query(None, description="GPS Latitude"),
    lon: Optional[float] = Query(None, description="GPS Longitude")
):
    """
    Fetch real-time weather and climatic averages via city name or GPS coordinates.
    Supports coordinate detection in city query strings.
    """
    if lat is not None and lon is not None:
        return fetch_weather_by_coordinates(lat, lon)
    elif city:
        coords = parse_coordinate_str(city)
        if coords:
            return fetch_weather_by_coordinates(coords[0], coords[1])
        return fetch_weather_by_city(city)
    else:
        return fetch_weather_by_city("telangana")

@router.get("/weather/ip", response_model=WeatherResponse)
def get_weather_by_ip(request: Request):
    """
    Auto-detect location and live weather based on client IP or network station.
    Provides instant fallback for devices without physical GPS hardware (desktops, laptops).
    """
    client_ip = request.client.host if request.client else None
    # Check for forwarded headers if behind proxy
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    return detect_weather_by_ip(client_ip)
