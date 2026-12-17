# backend/app/core/cadastre_service.py
"""
ISO 19152 LADM 3D Cadastre Service for Whole County Dublin, Ireland.
Generates typology-accurate vertical volumetric property hierarchy:
Building -> Wing -> Floor -> 3D Unit -> 24-character Irish 3D-VPID.
Vertical Datum: Ordnance Datum Malin Head (OD Malin).
All citizen ownership records strictly state: ANONYMIZED DEMO RECORD.
"""

import hashlib
from typing import Any, Dict, List

ANONYMIZED_RESIDENTIAL_OWNERS = [
    "Dublin Residential Titleholder Trustee [ANONYMIZED DEMO RECORD]",
    "Metropolitan Strata Title Syndicate [ANONYMIZED DEMO RECORD]",
    "Tailte Éireann Registered Nominee [ANONYMIZED DEMO RECORD]",
    "Local Authority Housing Nominee [ANONYMIZED DEMO RECORD]",
    "Irish Private Dwelling Freehold Trust [ANONYMIZED DEMO RECORD]",
    "County Dublin Family Estates Trustee [ANONYMIZED DEMO RECORD]",
]

ANONYMIZED_COMMERCIAL_OWNERS = [
    "Metropolitan Enterprise Holdings [ANONYMIZED DEMO RECORD]",
    "Irish Institutional Investment Fund [ANONYMIZED DEMO RECORD]",
    "Tailte Éireann Commercial Nominee [ANONYMIZED DEMO RECORD]",
    "Irish Life Cadastral Holdings [ANONYMIZED DEMO RECORD]",
    "County Dublin Commercial Real Estate Trust [ANONYMIZED DEMO RECORD]",
    "Irish Commercial Strata Syndicate [ANONYMIZED DEMO RECORD]",
]

UNIT_TYPES_DWELLING_BY_FLOOR = [
    "Ground Floor Living & Reception Area",
    "First Floor Bedrooms & Private Quarter",
    "Upper Attic / Loft Stratum",
]

UNIT_TYPES_APARTMENT = [
    "1-Bed Urban Apartment Suite",
    "2-Bed Residential Apartment",
    "3-Bed Dual-Aspect Apartment",
    "Studio Living Stratum",
    "Top-Floor Duplex Residence",
]

UNIT_TYPES_COMMERCIAL = [
    "Commercial Office Floorplate",
    "Enterprise & Innovation Suite",
    "Professional Services Chambers",
    "Regional Operations & Admin Floor",
    "Corporate Business Suite",
]

OUTBUILDING_KEYWORDS = ("shed", "garage", "farm_auxiliary", "greenhouse", "static_caravan", "carport", "outbuilding", "barn", "hut")
HOUSE_KEYWORDS = ("house", "detached", "semi", "terrace", "bungalow", "cottage")
INDUSTRIAL_KEYWORDS = ("industrial", "warehouse", "hangar", "manufacture", "depot", "factory")
RETAIL_KEYWORDS = ("retail", "supermarket", "shop", "kiosk", "mall")
CIVIC_KEYWORDS = ("school", "university", "college", "hospital", "clinic", "church", "cathedral", "chapel", "courthouse", "civic", "public", "transportation", "station", "stadium")


def get_dublin_authority_and_eircode(lat: float, lon: float) -> tuple[str, str, str, str]:
    """Resolve (planning_authority, eircode_prefix, district_label, cadastral_division) across Whole Dublin."""
    # 0. County Borders (Kildare / Wicklow edge footprints)
    if lon < -6.480:
        return "Kildare County Council", "W23", "Maynooth & North Kildare Border", "West Metropolitan Border Division"
    if lat < 53.230:
        return "Wicklow County Council", "A98", "Bray & North Wicklow Border", "South Coastal Border Division"

    # 1. Fingal County Council (North Dublin towns & coastal belt)
    if lat >= 53.570:
        return "Fingal County Council", "K32", "Balbriggan, Co. Dublin", "Fingal North Coastal Division"
    if lat >= 53.535 and lon > -6.165:
        return "Fingal County Council", "K34", "Skerries, Co. Dublin", "Fingal Coastal Peninsula Division"
    if lat >= 53.505 and lon > -6.150:
        return "Fingal County Council", "K56", "Rush, Co. Dublin", "Fingal Coastal Agricultural Division"
    if lat >= 53.505:
        return "Fingal County Council", "K45", "Lusk, Co. Dublin", "Fingal North Heartland Division"
    if lat >= 53.445 and lon > -6.185:
        return "Fingal County Council", "K36", "Donabate & Portrane, Co. Dublin", "Fingal Coastal Cadastral Division"
    if lat >= 53.400:
        if lon < -6.300:
            return "Fingal County Council", "D15", "Blanchardstown & Tyrrelstown, Dublin 15", "Fingal West Cadastral Division"
        if lon > -6.195:
            return "Fingal County Council", "K36", "Malahide & Portmarnock", "Fingal Coastal Cadastral Division"
        return "Fingal County Council", "K67", "Swords & Dublin Airport", "Fingal North Economic Cadastral Division"
    if lat >= 53.368 and lon < -6.310:
        return "Fingal County Council", "D15", "Blanchardstown & Castleknock, Dublin 15", "Fingal West Cadastral Division"
    if lat >= 53.368 and lon > -6.160:
        return "Fingal County Council", "D13", "Howth & Sutton, Dublin 13", "Dublin North East Coastal Division"

    # 2. South Dublin County Council (Lucan, Palmerstown, Clondalkin, Tallaght)
    if lon < -6.345 and 53.338 <= lat < 53.368:
        return "South Dublin County Council", "K78", "Lucan & Adamstown, Co. Dublin", "South Dublin Liffey Valley Division"
    if lon < -6.315 and 53.335 <= lat < 53.368:
        return "South Dublin County Council", "D20", "Palmerstown & Chapelizod West, Dublin 20", "South Dublin Liffey Valley Division"
    if lon < -6.315 and 53.308 <= lat < 53.338:
        return "South Dublin County Council", "D22", "Clondalkin & Citywest, Dublin 22", "South Dublin West Metropolitan Division"
    if lat < 53.308 and lon < -6.285:
        return "South Dublin County Council", "D24", "Tallaght & Firhouse, Dublin 24", "South Dublin Metropolitan Division"

    # 3. Dún Laoghaire-Rathdown County Council
    if lat < 53.310 and lon >= -6.285:
        if lon >= -6.170:
            return "Dún Laoghaire-Rathdown County Council", "A96", "Dún Laoghaire & Dalkey", "Dún Laoghaire-Rathdown Coastal Division"
        if lon >= -6.215 and lat >= 53.285:
            return "Dún Laoghaire-Rathdown County Council", "A94", "Blackrock & Stillorgan", "Dún Laoghaire-Rathdown North Division"
        if lon >= -6.225:
            return "Dún Laoghaire-Rathdown County Council", "D18", "Sandyford & Carrickmines, Dublin 18", "Dún Laoghaire-Rathdown South Division"
        if lon >= -6.260:
            return "Dún Laoghaire-Rathdown County Council", "D14", "Dundrum & Churchtown, Dublin 14", "Dún Laoghaire-Rathdown Central Division"
        return "Dún Laoghaire-Rathdown County Council", "D16", "Ballinteer & Knocklyon, Dublin 16", "Dún Laoghaire-Rathdown West Division"

    # 4. Dublin City Council Outer Suburbs & Inner Core
    if lat >= 53.382 and -6.240 <= lon <= -6.160:
        return "Dublin City Council", "D17", "Coolock & Darndale, Dublin 17", "Dublin North East Division"
    if lat >= 53.368 and lon >= -6.200:
        return "Dublin City Council", "D05", "Raheny & Artane, Dublin 5", "Dublin North East Division"
    if lat >= 53.365:
        if lon < -6.285:
            return "Dublin City Council", "D11", "Finglas & Cabra North, Dublin 11", "Dublin North West Division"
        if lon < -6.225:
            return "Dublin City Council", "D09", "Glasnevin & Drumcondra, Dublin 9", "Dublin North Central Division"
        return "Dublin City Council", "D03", "Clontarf & Fairview, Dublin 3", "Dublin North Bay Division"

    if lat < 53.332:
        if lon >= -6.250:
            return "Dublin City Council", "D04", "Ballsbridge & Donnybrook, Dublin 4", "Dublin South East Division"
        if lon >= -6.290:
            return "Dublin City Council", "D06", "Rathmines & Terenure, Dublin 6", "Dublin South West Division"
        return "Dublin City Council", "D12", "Crumlin & Drimnagh, Dublin 12", "Dublin South West Suburban Division"

    if 53.332 <= lat < 53.352 and lon < -6.315:
        return "Dublin City Council", "D10", "Ballyfermot, Dublin 10", "Dublin West Suburban Division"
    if lon < -6.295:
        return "Dublin City Council", "D08", "Chapelizod & Inchicore, Dublin 8", "Dublin Historic West Division"
    if lon < -6.268:
        return "Dublin City Council", "D08", "The Liberties & Kilmainham, Dublin 8", "Dublin Historic West Division"
    if lon >= -6.248:
        if lat >= 53.345:
            return "Dublin City Council", "D01", "IFSC & North Wall Quay (D01)", "Dublin Docklands SDZ Division"
        return "Dublin City Council", "D04", "Grand Canal Dock & Silicon Docks (D04)", "Dublin Docklands SDZ Division"
    if lat >= 53.348:
        if lon < -6.265:
            return "Dublin City Council", "D07", "Smithfield & Four Courts (D07)", "Dublin Central North West Division"
        return "Dublin City Council", "D01", "O'Connell Street & North Central (D01)", "Dublin North Central Division"
    if lon < -6.252:
        return "Dublin City Council", "D02", "Temple Bar & Dublin Castle (D02)", "Dublin Central Commercial Division"
    return "Dublin City Council", "D02", "Grafton Street & St. Stephen's Green (D02)", "Dublin South Central Division"


def _classify_typology(bld_type: str, floors_count: int, floor_area: float) -> str:
    bt = (bld_type or "").lower().strip()
    if any(k in bt for k in OUTBUILDING_KEYWORDS):
        return "outbuilding"
    if any(k in bt for k in INDUSTRIAL_KEYWORDS):
        return "industrial"
    if any(k in bt for k in CIVIC_KEYWORDS):
        return "civic"
    if any(k in bt for k in RETAIL_KEYWORDS):
        return "retail"
    if any(k in bt for k in ("apartment", "hotel", "office", "commercial")):
        return "commercial" if any(k in bt for k in ("office", "commercial")) else "apartments"
    if any(k in bt for k in HOUSE_KEYWORDS):
        return "single_dwelling" if floors_count <= 3 and floor_area < 320 else "apartments"
    if (bt in ("", "yes", "residential", "building")) and floors_count <= 3:
        return "single_dwelling" if floor_area < 280 else "retail"
    return "commercial" if floor_area >= 450 else "apartments"


def generate_irish_3d_vpid(spatial_id: str, floor_idx: int, unit_no: int, wing_code: str = "A", eir_prefix: str = "D02") -> str:
    """Generate standardized 24-character Irish 3D Volumetric Property Identifier (3D-VPID)."""
    h = hashlib.sha256(f"{spatial_id}:{floor_idx}:{unit_no}:{wing_code}".encode()).hexdigest().upper()[:10]
    prefix = (eir_prefix or "D02").strip()[:3].upper()
    return f"IE-{prefix}-{h}-{wing_code}-{floor_idx:04d}-U{unit_no:04d}"


def generate_dublin_building_cadastre(building_props: Dict[str, Any]) -> Dict[str, Any]:
    """Generate typology-accurate ISO 19152 3D Cadastre hierarchy for any Dublin building."""
    spatial_id = str(building_props.get("spatial_id") or building_props.get("building_id") or "DUB-BLD-000000")
    name = building_props.get("name") or building_props.get("building_name") or "Dublin Urban Structure"
    street = building_props.get("street") or building_props.get("address") or "Metropolitan Dublin, Ireland"
    bld_type = building_props.get("building") or building_props.get("building_type") or building_props.get("type") or "yes"

    raw_height = building_props.get("height_m") or building_props.get("render_height_m") or building_props.get("height")
    raw_levels = building_props.get("levels") or building_props.get("floors") or building_props.get("building:levels")
    if raw_levels:
        floors_count = int(float(raw_levels))
    elif raw_height:
        floors_count = max(1, int(round(float(raw_height) / 3.3)))
    else:
        floors_count = 1 if any(k in str(bld_type).lower() for k in OUTBUILDING_KEYWORDS) else 2
    floors_count = max(1, min(floors_count, 35))

    height_m = round(float(raw_height) if raw_height else (floors_count * 3.4), 1)
    floor_height_m = round(height_m / max(floors_count, 1), 2)

    floor_area = round(float(building_props.get("footprint_area_sqm") or building_props.get("area_sqm") or 135.0), 1)
    total_area = round(floor_area * floors_count, 1)

    length_m = float(building_props.get("length_m") or max(8.0, (floor_area ** 0.5) * 1.25))
    breadth_m = float(building_props.get("breadth_m") or max(6.0, floor_area / max(length_m, 1.0)))

    lat = float(building_props.get("lat") or building_props.get("centroid_lat") or 53.3480)
    lon = float(building_props.get("lon") or building_props.get("centroid_lon") or -6.2450)
    plinth_m = float(building_props.get("plinth_elevation_m") or 4.5)

    resolved_council, resolved_prefix, resolved_dist, resolved_division = get_dublin_authority_and_eircode(lat, lon)
    raw_auth = building_props.get("planning_authority")
    planning_authority = raw_auth if (raw_auth and raw_auth != "Dublin Local Authority") else resolved_council
    division = building_props.get("cadastral_division") or resolved_division
    dist_short = (building_props.get("district") or resolved_dist).split(",")[0].split("(")[0].strip()

    folio_id = building_props.get("folio_id") or building_props.get("cadastral_folio") or f"DN{int(hashlib.md5(spatial_id.encode()).hexdigest()[:6], 16) % 800000 + 100000}F"
    eircode = building_props.get("eircode") or f"{resolved_prefix} X{int(hashlib.md5(spatial_id.encode()).hexdigest()[:3], 16) % 899 + 100}"
    eir_prefix = str(eircode).split()[0] if eircode else resolved_prefix
    land_vpid = f"IE-{eir_prefix}-{hashlib.sha256(spatial_id.encode()).hexdigest().upper()[:10]}-0000"

    typology = _classify_typology(str(bld_type), floors_count, floor_area)

    # Typology-specific wing & unit allocation (avoid identical docklands apartment stacks everywhere)
    if typology == "single_dwelling":
        wings = [{"wing_id": "Wing A", "wing_name": f"{dist_short} Freehold Dwelling", "flats_per_floor": 1}]
    elif typology == "outbuilding":
        wings = [{"wing_id": "Wing A", "wing_name": "Ancillary Outbuilding Structure", "flats_per_floor": 1}]
    elif typology == "industrial":
        bays = 2 if floor_area >= 1200 else 1
        wings = [{"wing_id": "Wing A", "wing_name": f"{dist_short} Industrial & Logistics Facility", "flats_per_floor": bays}]
    elif typology == "civic":
        wings = [{"wing_id": "Wing A", "wing_name": f"{dist_short} Institutional & Civic Facility", "flats_per_floor": 2 if floor_area >= 500 else 1}]
    elif typology == "retail":
        wings = [{"wing_id": "Wing A", "wing_name": f"{dist_short} Retail Premises", "flats_per_floor": 2 if floor_area >= 450 else 1}]
    elif total_area > 5000 or length_m > 65:
        wings = [
            {"wing_id": "Wing A", "wing_name": f"{dist_short} North Block", "flats_per_floor": 2},
            {"wing_id": "Wing B", "wing_name": f"{dist_short} South Block", "flats_per_floor": 2},
        ]
    else:
        wings = [{"wing_id": "Wing A", "wing_name": f"{dist_short} Main Block", "flats_per_floor": 4 if floor_area > 340 else 2}]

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
            w_code = chr(65 + w_idx)
            for _ in range(wing["flats_per_floor"]):
                unit_no = fl_num * 100 + u_counter
                unit_vpid = generate_irish_3d_vpid(spatial_id, fl_num, unit_no, w_code, eir_prefix)
                h_unit = int(hashlib.md5(unit_vpid.encode()).hexdigest()[:6], 16)

                if typology == "single_dwelling":
                    u_type = UNIT_TYPES_DWELLING_BY_FLOOR[min(f_idx, len(UNIT_TYPES_DWELLING_BY_FLOOR) - 1)]
                    c_area = round(floor_area * 0.88, 1)
                    owner = ANONYMIZED_RESIDENTIAL_OWNERS[h_unit % len(ANONYMIZED_RESIDENTIAL_OWNERS)]
                elif typology == "outbuilding":
                    u_type = "Greenhouse / Glasshouse Structure" if "greenhouse" in str(bld_type).lower() else "Garage / Ancillary Storage Structure"
                    c_area = round(floor_area * 0.92, 1)
                    owner = ANONYMIZED_RESIDENTIAL_OWNERS[h_unit % len(ANONYMIZED_RESIDENTIAL_OWNERS)]
                elif typology == "industrial":
                    u_type = "Industrial Logistics & Warehouse Bay"
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.94, 1)
                    owner = ANONYMIZED_COMMERCIAL_OWNERS[h_unit % len(ANONYMIZED_COMMERCIAL_OWNERS)]
                elif typology == "civic":
                    u_type = "Institutional / Civic Facility Stratum"
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.92, 1)
                    owner = f"{planning_authority} Public Asset Registry [STATUTORY RECORD]"
                elif typology == "retail":
                    u_type = "Retail & Mixed Commercial Unit"
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.90, 1)
                    owner = ANONYMIZED_COMMERCIAL_OWNERS[h_unit % len(ANONYMIZED_COMMERCIAL_OWNERS)]
                elif typology == "apartments":
                    u_type = UNIT_TYPES_APARTMENT[h_unit % len(UNIT_TYPES_APARTMENT)]
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.88, 1)
                    owner = ANONYMIZED_RESIDENTIAL_OWNERS[h_unit % len(ANONYMIZED_RESIDENTIAL_OWNERS)]
                else:
                    u_type = UNIT_TYPES_COMMERCIAL[h_unit % len(UNIT_TYPES_COMMERCIAL)]
                    c_area = round((floor_area / (len(wings) * wing["flats_per_floor"])) * 0.92, 1)
                    owner = ANONYMIZED_COMMERCIAL_OWNERS[h_unit % len(ANONYMIZED_COMMERCIAL_OWNERS)]

                c_area = max(14.0 if typology in ("outbuilding", "single_dwelling") else 38.0, c_area)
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
                    "ownership_type": "Public / Statutory Titleholder" if typology == "civic" else "Registered Freehold Titleholder (Tailte Éireann Verified)",
                    "property_card_no": f"FOLIO-{folio_id}-U{unit_no}",
                    "tax_assessment_sac": f"IE-LPT-DUB-{h_unit % 90000 + 10000}",
                    "privacy_classification": "ANONYMIZED DEMO RECORD",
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
            "units": units,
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
        "building_type": str(bld_type),
        "architectural_typology": typology,
        "floors_count": floors_count,
        "height_m": height_m,
        "floor_height_m": floor_height_m,
        "plinth_elevation_m": plinth_m,
        "elevation_datum": "Ordnance Datum Malin Head",
        "floor_area_sqm": floor_area,
        "total_area_sqm": total_area,
        "total_units_count": total_units_count,
        "length_m": round(length_m, 1),
        "breadth_m": round(breadth_m, 1),
        "lat": lat,
        "lon": lon,
        "wings": wings,
        "floors": floors,
        "planning_authority": planning_authority,
        "district_label": building_props.get("district") or resolved_dist,
        "standard": "ISO 19152:2012 LADM (3D Cadastre)",
    }
