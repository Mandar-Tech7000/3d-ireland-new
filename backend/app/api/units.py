from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List

router = APIRouter(prefix="/api/v1/cadastre", tags=["3D Property Units"])

ALL_UNITS = []
REGISTRY_BY_VPID = {}
REGISTRY_BY_BUILDING = {}

def get_all_units():
    return ALL_UNITS

def set_units_registry(units: list):
    global ALL_UNITS, REGISTRY_BY_VPID, REGISTRY_BY_BUILDING
    ALL_UNITS.clear()
    ALL_UNITS.extend(units)
    REGISTRY_BY_VPID.clear()
    REGISTRY_BY_VPID.update({u["vpid_3d"]: u for u in units})
    REGISTRY_BY_BUILDING.clear()
    for u in units:
        b_id = u["building_id"]
        REGISTRY_BY_BUILDING.setdefault(b_id, []).append(u)

@router.get("/units")
def list_units(
    tier: Optional[str] = Query(None, description="Filter by tier: A or U"),
    building_id: Optional[str] = Query(None, description="Filter by building ID"),
    limit: int = Query(500, le=2000)
):
    results = ALL_UNITS
    if tier:
        results = [u for u in results if u.get("tier") == tier.upper()]
    if building_id:
        results = [u for u in results if u.get("building_id") == building_id]
    return results[:limit]

@router.get("/units/{vpid}")
def get_unit_by_vpid(vpid: str):
    unit = REGISTRY_BY_VPID.get(vpid)
    if not unit:
        raise HTTPException(status_code=404, detail=f"3D-VPID '{vpid}' not registered in Dublin cadastre")
    return unit

@router.get("/buildings/{building_id}/units")
def get_building_units(building_id: str):
    units = REGISTRY_BY_BUILDING.get(building_id, [])
    if not units:
        raise HTTPException(status_code=404, detail=f"No 3D units found for building '{building_id}'")
    return {
        "building_id": building_id,
        "total_units": len(units),
        "units": units
    }
