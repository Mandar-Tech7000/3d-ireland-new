import json
from pathlib import Path
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1/cadastre", tags=["Dublin Cadastre Layers"])

RAW_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data" / "raw"

LAYER_FILES = {
    "buildings": ("dublin_buildings.geojson", "Dublin Buildings"),
    "roads": ("dublin_roads.geojson", "Dublin Roads"),
    "water": ("dublin_water.geojson", "Dublin Waterways"),
    "subsurface": ("dublin_subsurface.geojson", "Dublin Subsurface Infrastructure"),
    "folios": ("dublin_cadastral_parcels.geojson", "Tailte Éireann Cadastral Folios"),
}


def _load_layer(key: str):
    filename, label = LAYER_FILES[key]
    path = RAW_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Layer '{label}' not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@router.get("/buildings")
def get_buildings():
    return _load_layer("buildings")


@router.get("/roads")
def get_roads():
    return _load_layer("roads")


@router.get("/water")
def get_water():
    return _load_layer("water")


@router.get("/subsurface")
def get_subsurface():
    return _load_layer("subsurface")


@router.get("/folios")
def get_folios():
    return _load_layer("folios")
