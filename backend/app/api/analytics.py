from fastapi import APIRouter
from backend.app.api.units import get_all_units

router = APIRouter(prefix="/api/v1/analytics", tags=["Dublin Cadastre Analytics"])

@router.get("/summary")
def get_analytics_summary():
    units = get_all_units()
    total_units = len(units)
    total_volume = sum(u.get("volume_m3", 0) for u in units)
    total_area = sum(u.get("floor_area_sqm", 0) for u in units)
    
    superstructure_units = [u for u in units if u.get("tier") == "A"]
    subsurface_units = [u for u in units if u.get("tier") == "U"]
    unique_buildings = len(set(u["building_id"] for u in units))

    return {
        "jurisdiction": "Dublin City Council & Tailte Éireann",
        "spatial_reference": "EPSG:2157 (Irish Transverse Mercator)",
        "vertical_datum": "Ordnance Datum Malin Head (OD Malin)",
        "metrics": {
            "total_registered_3d_units": total_units,
            "unique_cadastral_superstructures": unique_buildings,
            "superstructure_units": len(superstructure_units),
            "subterranean_basement_units": len(subsurface_units),
            "aggregate_enclosed_volume_m3": round(total_volume, 2),
            "aggregate_gross_floor_area_sqm": round(total_area, 2),
            "estimated_commercial_rateable_sqm": round(total_area * 0.62, 2),
            "residential_apartment_units": sum(1 for u in superstructure_units if "Apartment" in u.get("use_type", "") or "Penthouse" in u.get("use_type", "")),
            "subterranean_parking_capacity_bays": len(subsurface_units) * 45
        }
    }
