# backend/app/core/cadastre_service.py
"""
ISO 19152 LADM 3D Cadastre Service for Whole Dublin, Ireland.
Generates full vertical volumetric property hierarchy:
Building -> Wing -> Floor -> 3D Unit -> 24-character Irish 3D-VPID.
Vertical Datum: Ordnance Datum Malin Head (OD Malin).
All citizen ownership records strictly state: ANONYMIZED DEMO RECORD.
"""

import hashlib
from typing import Dict, Any, List, Optional

ANONYMIZED_RESIDENTIAL_OWNERS = [
    "Dublin Residential Titleholder Trustee [ANONYMIZED DEMO RECORD]",
    "Metropolitan Strata Title Syndicate [ANONYMIZED DEMO RECORD]",
    "Tailte Éireann Registered Nominee [ANONYMIZED DEMO RECORD]",
    "Local Authority Housing Nominee [ANONYMIZED DEMO RECORD]",
    "Irish Private Dwelling Freehold Trust [ANONYMIZED DEMO RECORD]",
    "County Dublin Family Estates Trustee [ANONYMIZED DEMO RECORD]",
]

ANONYMIZED_COMMERCIAL_OWNERS = [
    "Docklands Commercial Real Estate Trust [ANONYMIZED DEMO RECORD]",
    "Irish Institutional Investment Fund [ANONYMIZED DEMO RECORD]",
    "Tailte Éireann Commercial Nominee [ANONYMIZED DEMO RECORD]",
    "Metropolitan Enterprise Holdings [ANONYMIZED DEMO RECORD]",
    "Irish Life Cadastral Holdings [ANONYMIZED DEMO RECORD]",
    "Dublin Commercial Strata Syndicate [ANONYMIZED DEMO RECORD]",
]

ANONYMIZED_DEMO_OWNERS = ANONYMIZED_RESIDENTIAL_OWNERS + ANONYMIZED_COMMERCIAL_OWNERS

UNIT_TYPES_RESIDENTIAL = [
    "1-Bed Contemporary Docklands Suite",
    "2-Bed Waterfront Luxury Apartment",
    "3-Bed Executive Penthouse Unit",
    "Studio Urban Living Unit",
    "Duplex Sky Villa"
]

UNIT_TYPES_COMMERCIAL = [
    "Grade-A Financial Services Floorplate",
    "Tech Multinational Innovation Lab",
    "Legal & Professional Services Chambers",
    "Diplomatic Mission Commercial Suite",
    "Corporate Executive Headquarters"
]

def get_dublin_cadastral_division(lat: float, lon: float, street: str = "") -> str:
    s_lower = street.lower()
    if "quay" in s_lower or "dock" in s_lower or "liffey" in s_lower:
        return "Dublin Docklands & Liffey Strategic Development Zone"
    elif "ballsbridge" in s_lower or (lat < 53.3350 and lon > -6.2400):
        return "Ballsbridge & Dublin South East Division"
    elif lat > 53.3600 and lon < -6.2400:
        return "Drumcondra & Dublin North Metro Division"
    elif lat > 53.4000:
        return "Fingal & Dublin Airport Economic Zone"
    elif lat < 53.3000 and lon > -6.1600:
        return "Dún Laoghaire-Rathdown Coastal Division"
    elif lat < 53.3000 and lon < -6.3200:
        return "South Dublin & Tallaght Metropolitan District"
    elif lon < -6.3000 and lat > 53.3400:
        return "Phoenix Park & Heuston Gateway"
    elif lon < -6.2600:
        return "Dublin South City Centre (D02/D08)"
    else:
        return "Dublin City Central Business District"

def get_dublin_authority_and_eircode(lat: float, lon: float) -> tuple[str, str, str]:
    """Resolves (planning_authority, eircode_prefix, district_label) for any coordinate in County Dublin."""
    if lat >= 53.400:
        if lon < -6.300:
            return "Fingal County Council", "D15", "Blanchardstown & Dublin 15"
        elif lon > -6.195:
            return "Fingal County Council", "K36", "Malahide & Portmarnock"
        return "Fingal County Council", "K67", "Swords & Dublin Airport"
    if lat >= 53.368 and lon < -6.320:
        return "Fingal County Council", "D15", "Blanchardstown, Dublin 15"
    if lat >= 53.368 and lon > -6.160:
        return "Fingal County Council", "D13", "Howth & Sutton, Dublin 13"
    if lon < -6.320 and lat < 53.368:
        if lat >= 53.338:
            return "South Dublin County Council", "K78", "Lucan & Palmerstown, Dublin 20"
        return "South Dublin County Council", "D24", "Tallaght & Clondalkin, Dublin 24"
    if lat < 53.305 and lon < -6.290:
        return "South Dublin County Council", "D24", "Tallaght & Rathfarnham, Dublin 24"
    if lat < 53.310 and lon >= -6.290:
        if lon >= -6.175:
            return "Dún Laoghaire-Rathdown County Council", "A96", "Dún Laoghaire & Dalkey"
        elif lon >= -6.215 and lat >= 53.290:
            return "Dún Laoghaire-Rathdown County Council", "A94", "Blackrock & Stillorgan"
        return "Dún Laoghaire-Rathdown County Council", "D18", "Sandyford & Dundrum, Dublin 18"
    if lat >= 53.365:
        if lon < -6.285:
            return "Dublin City Council", "D11", "Finglas & Cabra, Dublin 11"
        elif lon < -6.225:
            return "Dublin City Council", "D09", "Glasnevin & Drumcondra, Dublin 9"
        return "Dublin City Council", "D03", "Clontarf & Raheny, Dublin 3"
    if lat < 53.330:
        if lon >= -6.250:
            return "Dublin City Council", "D04", "Ballsbridge & Donnybrook, Dublin 4"
        return "Dublin City Council", "D06", "Rathmines & Terenure, Dublin 6"
    if lon < -6.268:
        return "Dublin City Council", "D08", "The Liberties & Kilmainham, Dublin 8"
    if lon >= -6.248:
        return ("Dublin City Council", "D01", "IFSC & North Wall Quay (D01)") if lat >= 53.345 else ("Dublin City Council", "D04", "Grand Canal Dock & Silicon Docks (D04)")
    if lat >= 53.348:
        return ("Dublin City Council", "D07", "Smithfield & Four Courts (D07)") if lon < -6.265 else ("Dublin City Council", "D01", "O'Connell Street & North Central (D01)")
    return "Dublin City Council", "D02", "Dublin City Centre (D02)"


def generate_irish_3d_vpid(spatial_id: str, floor_idx: int, unit_no: int, wing_code: str = "A", eir_prefix: str = "D02") -> str:
    """
    Generates standardized 24-character Irish 3D Volumetric Property Identifier (3D-VPID).
    Format: IE-{eir_prefix}-{parcel_hash}-{wing}-{floor:04d}-U{unit_no:04d}
    Example: IE-D02-7B49A8F1C2-A-0004-U0402
    """
    h = hashlib.sha256(f"{spatial_id}:{floor_idx}:{unit_no}:{wing_code}".encode()).hexdigest().upper()[:10]
    prefix = (eir_prefix or "D02").strip()[:3].upper()
    return f"IE-{prefix}-{h}-{wing_code}-{floor_idx:04d}-U{unit_no:04d}"

def generate_dublin_building_cadastre(building_props: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates complete ISO 19152 3D Cadastre hierarchy for a Dublin building.
    """
    spatial_id = str(building_props.get("spatial_id") or building_props.get("building_id") or "DUB-BLD-000000")
    name = building_props.get("name") or building_props.get("building_name") or "Dublin Urban Structure"
    street = building_props.get("street") or building_props.get("address") or "Metropolitan Dublin, Ireland"
    bld_type = building_props.get("building_type") or building_props.get("type") or "commercial"
    
    floors_count = int(building_props.get("levels") or building_props.get("floors") or 5)
    floors_count = max(1, min(floors_count, 35))
    
    height_m = float(building_props.get("height_m") or building_props.get("height") or (floors_count * 3.4))
    floor_height_m = round(height_m / max(floors_count, 1), 2)
    
    floor_area = float(building_props.get("footprint_area_sqm") or building_props.get("area_sqm") or 350.0)
    total_area = round(floor_area * floors_count, 1)
    
    length_m = float(building_props.get("length_m") or 32.0)
    breadth_m = float(building_props.get("breadth_m") or 22.0)
    
    lat = float(building_props.get("lat") or building_props.get("centroid_lat") or 53.3480)
    lon = float(building_props.get("lon") or building_props.get("centroid_lon") or -6.2450)
    plinth_m = float(building_props.get("plinth_elevation_m") or 4.5)

    resolved_council, resolved_prefix, resolved_dist = get_dublin_authority_and_eircode(lat, lon)
    raw_auth = building_props.get("planning_authority")
    planning_authority = raw_auth if (raw_auth and raw_auth != "Dublin Local Authority") else resolved_council
    division = building_props.get("cadastral_division") or get_dublin_cadastral_division(lat, lon, street)
    folio_id = building_props.get("folio_id") or building_props.get("cadastral_folio") or f"DN{int(hashlib.md5(spatial_id.encode()).hexdigest()[:6], 16) % 800000 + 100000}F"
    eircode = building_props.get("eircode") or f"{resolved_prefix} X{int(hashlib.md5(spatial_id.encode()).hexdigest()[:3], 16) % 900 + 100}"
    eir_prefix = str(eircode).split()[0] if eircode else resolved_prefix

    land_vpid = f"IE-{eir_prefix}-{hashlib.sha256(spatial_id.encode()).hexdigest().upper()[:10]}-0000"

    # Determine Wings / Cores
    if total_area > 5000 or length_m > 65:
        wings = [
            {"wing_id": "Wing A", "wing_name": "Liffey Waterfront Tower", "flats_per_floor": 2},
            {"wing_id": "Wing B", "wing_name": "South Plaza Tower", "flats_per_floor": 2}
        ]
    else:
        wings = [
            {"wing_id": "Wing A", "wing_name": "Main Building Core", "flats_per_floor": 4 if floor_area > 320 else 2}
        ]

    total_units_count = sum(w["flats_per_floor"] for w in wings) * floors_count
    uds_pct = round(100.0 / max(total_units_count, 1), 2)

    floors: List[Dict[str, Any]] = []

    for f_idx in range(floors_count):
        fl_num = f_idx + 1
        fl_elev_bot = round(plinth_m + f_idx * floor_height_m, 2)
        fl_elev_top = round(fl_elev_bot + floor_height_m, 2)
        
        fl_label = "Ground Level (Plinth)" if f_idx == 0 else f"Level {fl_num}"
        
        units: List[Dict[str, Any]] = []
        u_counter = 1
        
        for w_idx, wing in enumerate(wings):
            w_code = chr(65 + w_idx)  # A, B
            for _ in range(wing["flats_per_floor"]):
                unit_no = fl_num * 100 + u_counter
                unit_vpid = generate_irish_3d_vpid(spatial_id, fl_num, unit_no, w_code, eir_prefix)
                
                h_unit = int(hashlib.md5(unit_vpid.encode()).hexdigest()[:6], 16)
                
                is_res = any(k in bld_type.lower() for k in ("res", "house", "apart", "terrace", "semi", "detached", "bungalow", "dorm", "yes"))
                if is_res and floors_count <= 6:
                    u_type = UNIT_TYPES_RESIDENTIAL[h_unit % len(UNIT_TYPES_RESIDENTIAL)]
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.88, 1)
                    owner = ANONYMIZED_RESIDENTIAL_OWNERS[h_unit % len(ANONYMIZED_RESIDENTIAL_OWNERS)]
                else:
                    u_type = UNIT_TYPES_COMMERCIAL[h_unit % len(UNIT_TYPES_COMMERCIAL)]
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.92, 1)
                    owner = ANONYMIZED_COMMERCIAL_OWNERS[h_unit % len(ANONYMIZED_COMMERCIAL_OWNERS)]
                
                c_area = max(38.0, c_area)
                b_area = round(c_area * 1.14, 1)
                
                units.append({
                    "unit_id": unit_vpid,
                    "unit_number": unit_no,
                    "wing_id": wing["wing_name"],
                    "floor_index": f_idx,
                    "floor_label": fl_label,
                    "unit_vpid": unit_vpid,
                    "unit_ulpin": unit_vpid,
                    "unit_type": u_type,
                    "carpet_area_sqm": c_area,
                    "carpet_area_sqft": round(c_area * 10.7639, 1),
                    "built_up_area_sqm": b_area,
                    "undivided_share_pct": uds_pct,
                    "uds_percentage": f"{uds_pct}%",
                    "elevation_bottom_od_malin": fl_elev_bot,
                    "elevation_top_od_malin": fl_elev_top,
                    "datum": "Ordnance Datum Malin Head (OD Malin)",
                    "crs": "ITM (EPSG:2157) / WGS84 (EPSG:4326)",
                    "owner_name": owner,
                    "ownership_type": "Registered Freehold Titleholder (Tailte Éireann Verified)",
                    "property_card_no": f"FOLIO-{folio_id}-U{unit_no}",
                    "tax_assessment_sac": f"IE-LPT-DUB-{h_unit % 90000 + 10000}",
                    "privacy_classification": "ANONYMIZED DEMO RECORD"
                })
                u_counter += 1

        floors.append({
            "floor_index": f_idx,
            "floor_number": fl_num,
            "floor_label": fl_label,
            "elevation_bottom_od_malin": fl_elev_bot,
            "elevation_top_od_malin": fl_elev_top,
            "floor_height_m": floor_height_m,
            "units_count": len(units),
            "units": units
        })

    return {
        "spatial_id": spatial_id,
        "building_id": spatial_id,
        "name": name,
        "street": street,
        "district": division,
        "cadastral_division": division,
        "folio_id": folio_id,
        "land_ulpin": land_vpid,
        "land_vpid": land_vpid,
        "cts_no": f"Cadastral Folio {folio_id}, {division}",
        "eircode": eircode,
        "building_type": bld_type,
        "floors_count": floors_count,
        "height_m": height_m,
        "floor_height_m": floor_height_m,
        "plinth_elevation_m": plinth_m,
        "elevation_datum": "Ordnance Datum Malin Head",
        "floor_area_sqm": floor_area,
        "total_area_sqm": total_area,
        "total_units_count": total_units_count,
        "length_m": length_m,
        "breadth_m": breadth_m,
        "lat": lat,
        "lon": lon,
        "wings": wings,
        "floors": floors,
        "planning_authority": planning_authority,
        "district_label": building_props.get("district") or resolved_dist,
        "standard": "ISO 19152:2012 LADM (3D Cadastre)"
    }
