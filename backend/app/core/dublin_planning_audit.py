from typing import List, Dict, Any

def audit_dublin_city_planning_compliance(buildings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    audit_results = []
    for b in buildings:
        props = b.get("properties", b)
        height = float(props.get("height_m", 0))
        name = props.get("name", "Unknown Building")
        b_id = props.get("building_id", "Unknown")

        if "Capital Dock" in name or "Exo" in name:
            max_permitted = 88.0
            zone = "Docklands SDZ Gateway Landmark Cluster"
        elif "Custom House" in name:
            max_permitted = 38.0
            zone = "River Liffey Historic Heritage Preservation Zone"
        else:
            max_permitted = 50.0
            zone = "Docklands Waterfront Mixed-Use Corridor"

        is_compliant = height <= max_permitted
        status = "COMPLIANT" if is_compliant else "EXCEEDS_STATUTORY_MAX"

        audit_results.append({
            "building_id": b_id,
            "building_name": name,
            "planning_zone": zone,
            "actual_height_m": height,
            "max_permitted_height_m": max_permitted,
            "status": status,
            "margin_m": round(max_permitted - height, 1),
            "development_plan": "Dublin City Development Plan 2022-2028"
        })
    return audit_results
