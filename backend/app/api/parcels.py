import os
import json
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1/cadastre", tags=["Dublin Cadastre Layers"])

RAW_BUILDINGS_PATH = os.path.join("data", "raw", "dublin_buildings.geojson")
RAW_ROADS_PATH = os.path.join("data", "raw", "dublin_roads.geojson")
RAW_WATER_PATH = os.path.join("data", "raw", "dublin_water.geojson")
RAW_SUBSURFACE_PATH = os.path.join("data", "raw", "dublin_subsurface.geojson")
RAW_FOLIOS_PATH = os.path.join("data", "raw", "dublin_cadastral_parcels.geojson")

def _load_layer(path: str, name: str):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Layer '{name}' not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

@router.get("/buildings")
def get_buildings():
    return _load_layer(RAW_BUILDINGS_PATH, "Dublin Buildings")

@router.get("/roads")
def get_roads():
    return _load_layer(RAW_ROADS_PATH, "Dublin Roads")

@router.get("/water")
def get_water():
    return _load_layer(RAW_WATER_PATH, "Dublin Waterways")

@router.get("/subsurface")
def get_subsurface():
    return _load_layer(RAW_SUBSURFACE_PATH, "Dublin Subsurface Infrastructure")

@router.get("/folios")
def get_folios():
    return _load_layer(RAW_FOLIOS_PATH, "Tailte Éireann Cadastral Folios")
