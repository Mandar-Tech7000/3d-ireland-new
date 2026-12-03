from typing import List, Dict, Any
from shapely.geometry import Polygon
from backend.app.core.irish_3d_vpid_generator import generate_irish_3d_vpid, generate_tailte_folio_substratum
from backend.app.core.gis_processor import compute_itm_metrics

def segment_dublin_building_into_3d_parcels(
    footprint_wgs84: Polygon,
    plinth_elevation_od_malin: float,
    total_height_m: float,
    levels: int,
    building_id: str,
    folio_id: str,
    eircode: str,
    building_name: str,
    building_type: str,
    subsurface_levels: int = 0,
    units_per_floor: int = 2
) -> List[Dict[str, Any]]:
    levels = max(1, levels)
    floor_height = total_height_m / levels
    metrics = compute_itm_metrics(footprint_wgs84)
    total_footprint_sqm = metrics["area_sqm"]
    centroid_lon = metrics["centroid_lon"]
    centroid_lat = metrics["centroid_lat"]
    coords_2d = list(footprint_wgs84.exterior.coords)
    minx, miny, maxx, maxy = footprint_wgs84.bounds

    units = []

    # Basements
    if subsurface_levels > 0:
        basement_height = 3.2
        for b_lvl in range(1, subsurface_levels + 1):
            z_max_b = round(plinth_elevation_od_malin - (b_lvl - 1) * basement_height, 2)
            z_min_b = round(plinth_elevation_od_malin - b_lvl * basement_height, 2)
            unit_code = f"B{b_lvl:02d}01"
            
            vpid = generate_irish_3d_vpid(
                eircode_routing=eircode,
                lon=centroid_lon,
                lat=centroid_lat,
                tier="U",
                level=-b_lvl,
                unit_id=unit_code
            )
            title = generate_tailte_folio_substratum(folio_id, -b_lvl, unit_code)

            units.append({
                "vpid_3d": vpid,
                "building_id": building_id,
                "building_name": building_name,
                "folio_id": folio_id,
                "substratum_title": title,
                "floor_number": -b_lvl,
                "unit_id": unit_code,
                "tier": "U",
                "tier_label": "Subterranean Basement / Car Park",
                "use_type": "Underground Parking & Plant Room",
                "z_min_od_malin": z_min_b,
                "z_max_od_malin": z_max_b,
                "floor_height_m": basement_height,
                "floor_area_sqm": round(total_footprint_sqm, 2),
                "volume_m3": round(total_footprint_sqm * basement_height, 2),
                "lpt_band": "Exempt (Subterranean Ancillary)",
                "registered_tenure": "Commonhold Facility",
                "validity_status": "VALID",
                "bbox_3d": {
                    "xmin": minx, "ymin": miny, "zmin": z_min_b,
                    "xmax": maxx, "ymax": maxy, "zmax": z_max_b
                },
                "coordinates_3d": {
                    "bottom_slab": [[x, y, z_min_b] for x, y in coords_2d],
                    "top_slab": [[x, y, z_max_b] for x, y in coords_2d]
                }
            })

    # Superstructure floors
    for lvl in range(1, levels + 1):
        z_min = round(plinth_elevation_od_malin + (lvl - 1) * floor_height, 2)
        z_max = round(plinth_elevation_od_malin + lvl * floor_height, 2)
        
        is_penthouse = (lvl == levels and levels >= 6)
        is_ground = (lvl == 1)

        actual_units = 1 if is_penthouse else units_per_floor
        unit_area = round(total_footprint_sqm / actual_units, 2)
        unit_volume = round(unit_area * floor_height, 2)

        for u in range(1, actual_units + 1):
            if is_penthouse:
                unit_code = f"PH{lvl:02d}"
                use_desc = "Luxury Sky Penthouse Residence"
                lpt = "Band 15 (> €1.50m)"
            elif is_ground:
                unit_code = f"G{u:02d}"
                use_desc = "Ground Retail / Lobby" if "commercial" in building_type else "Ground Residential"
                lpt = "Commercial Rateable Valuation" if "commercial" in building_type else "Band 5 (€400k - €450k)"
            else:
                unit_code = f"U{lvl:02d}{u:02d}"
                use_desc = "Commercial Grade A Office" if "commercial" in building_type else "Waterfront Apartment"
                lpt = "Commercial Rateable Valuation" if "commercial" in building_type else f"Band {min(12, 4 + lvl // 2)} (€{350 + lvl * 25}k)"

            vpid_3d = generate_irish_3d_vpid(
                eircode_routing=eircode,
                lon=centroid_lon,
                lat=centroid_lat,
                tier="A",
                level=lvl,
                unit_id=unit_code
            )
            title = generate_tailte_folio_substratum(folio_id, lvl, unit_code)

            units.append({
                "vpid_3d": vpid_3d,
                "building_id": building_id,
                "building_name": building_name,
                "folio_id": folio_id,
                "substratum_title": title,
                "floor_number": lvl,
                "unit_id": unit_code,
                "tier": "A",
                "tier_label": "Superstructure Strata",
                "use_type": use_desc,
                "z_min_od_malin": z_min,
                "z_max_od_malin": z_max,
                "floor_height_m": round(floor_height, 2),
                "floor_area_sqm": unit_area,
                "volume_m3": unit_volume,
                "lpt_band": lpt,
                "registered_tenure": "Long Leasehold (999 Years)",
                "validity_status": "VALID",
                "bbox_3d": {
                    "xmin": minx, "ymin": miny, "zmin": z_min,
                    "xmax": maxx, "ymax": maxy, "zmax": z_max
                },
                "coordinates_3d": {
                    "bottom_slab": [[x, y, z_min] for x, y in coords_2d],
                    "top_slab": [[x, y, z_max] for x, y in coords_2d]
                }
            })

    return units
