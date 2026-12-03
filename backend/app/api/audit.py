import os
import json
from fastapi import APIRouter
from backend.app.core.topology_validator import audit_dublin_3d_spatial_topology
from backend.app.core.dublin_planning_audit import audit_dublin_city_planning_compliance
from backend.app.api.units import get_all_units

router = APIRouter(prefix="/api/v1/audit", tags=["Verification & Compliance"])
RAW_BUILDINGS_PATH = os.path.join("data", "raw", "dublin_buildings.geojson")

@router.get("/topology")
def run_topology_audit():
    units = get_all_units()
    anomalies = audit_dublin_3d_spatial_topology(units)
    return {
        "standard": "ISO 19152:2012 / LADM 3D Volumetric Standard",
        "units_audited": len(units),
        "anomalies_detected": len(anomalies),
        "status": "PASS" if len(anomalies) == 0 else "ANOMALIES_FLAGGED",
        "anomalies": anomalies
    }

@router.get("/planning")
def run_planning_audit():
    if not os.path.exists(RAW_BUILDINGS_PATH):
        return {"error": "Buildings layer missing"}
    with open(RAW_BUILDINGS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    results = audit_dublin_city_planning_compliance(data["features"])
    compliant_count = sum(1 for r in results if r["status"] == "COMPLIANT")
    return {
        "framework": "Dublin City Development Plan 2022-2028 (DCCDP)",
        "buildings_evaluated": len(results),
        "compliant_count": compliant_count,
        "compliance_rate_pct": round((compliant_count / len(results)) * 100, 1),
        "evaluations": results
    }
