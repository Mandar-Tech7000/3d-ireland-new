from typing import List, Dict, Any

def audit_dublin_3d_spatial_topology(
    parcels: List[Dict[str, Any]], 
    subsurface_assets: List[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    anomalies = []
    b_map = {}
    for p in parcels:
        b_map.setdefault(p["building_id"], []).append(p)
        
    for b_id, p_list in b_map.items():
        sorted_floors = sorted(p_list, key=lambda x: (x["floor_number"], x["unit_id"]))
        for i in range(len(sorted_floors) - 1):
            curr = sorted_floors[i]
            nxt = sorted_floors[i+1]
            if curr["floor_number"] < nxt["floor_number"]:
                if curr["z_max_od_malin"] > nxt["z_min_od_malin"]:
                    anomalies.append({
                        "type": "VERTICAL_SLAB_PENETRATION",
                        "severity": "CRITICAL",
                        "affected_ids": [curr["vpid_3d"], nxt["vpid_3d"]],
                        "details": f"Floor {curr['floor_number']} ceiling ({curr['z_max_od_malin']}m OD Malin) penetrates Floor {nxt['floor_number']} floor slab ({nxt['z_min_od_malin']}m OD Malin)."
                    })
            if curr["z_max_od_malin"] <= curr["z_min_od_malin"] or curr.get("volume_m3", 0) <= 0:
                anomalies.append({
                    "type": "DEGENERATE_3D_VOLUME",
                    "severity": "HIGH",
                    "affected_ids": [curr["vpid_3d"]],
                    "details": f"Unit {curr['unit_id']} possesses degenerate non-positive vertical thickness."
                })

    for p in parcels:
        if p.get("tier") == "U":
            z_min = p.get("z_min_od_malin", 0)
            if z_min < -15.0:
                anomalies.append({
                    "type": "SUBSURFACE_EASEMENT_ENCROACHMENT",
                    "severity": "WARNING",
                    "affected_ids": [p["vpid_3d"]],
                    "details": f"Deep basement stratum at {z_min}m OD Malin intersects statutory 15m underground rail protection corridor."
                })

    return anomalies
