import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path("d:/dublin-3d-cadastre").resolve()))

from backend.app.main import find_nearest_dublin_road, get_dublin_district_info, calculate_polygon_area_sqm
import json

with open("data/raw/dublin_buildings.geojson", "r", encoding="utf-8") as f:
    d = json.load(f)

feats = d["features"][:1000]
t0 = time.time()
for f in feats:
    geom = f.get("geometry", {})
    coords = geom.get("coordinates", [])
    ring = coords[0] if geom.get("type") == "Polygon" else (coords[0][0] if coords else [])
    if ring:
        clon = sum(p[0] for p in ring) / len(ring)
        clat = sum(p[1] for p in ring) / len(ring)
        dist_name, zone, council, eir_prefix = get_dublin_district_info(clon, clat)
        street = find_nearest_dublin_road(clon, clat)

elapsed = time.time() - t0
print(f"1000 features took {elapsed:.2f} seconds. Total 55k will take ~{elapsed * 55.5:.1f}s")

