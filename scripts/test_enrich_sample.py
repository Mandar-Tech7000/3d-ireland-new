import sys
from pathlib import Path
sys.path.insert(0, str(Path("d:/dublin-3d-cadastre").resolve()))

from backend.app.main import find_nearest_dublin_road, get_dublin_district_info, calculate_polygon_area_sqm
import json

with open("data/raw/dublin_buildings.geojson", "r", encoding="utf-8") as f:
    d = json.load(f)

for f in d["features"][:10]:
    geom = f.get("geometry", {})
    coords = geom.get("coordinates", [])
    ring = coords[0] if geom.get("type") == "Polygon" else (coords[0][0] if coords else [])
    if ring:
        clon = sum(p[0] for p in ring) / len(ring)
        clat = sum(p[1] for p in ring) / len(ring)
        area = calculate_polygon_area_sqm(ring, clat)
        dist_name, zone, council, eir_prefix = get_dublin_district_info(clon, clat)
        street = find_nearest_dublin_road(clon, clat)
        p = f.get("properties", {})
        print(f"ID={p.get('id')}: {street} | {dist_name} | {council} | {eir_prefix} | Area={area:.1f}m²")
