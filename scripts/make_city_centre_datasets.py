import json
import math
import shutil
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
RAW_DIR = BASE_DIR / "data" / "raw"

# Dublin City Centre Bounding Box
# West: -6.295 (Heuston Station, Guinness, Royal Hospital)
# East: -6.220 (Point Square, 3Arena, Silicon Docks, Grand Canal Basin)
# South: 53.330 (Grand Canal, Portobello, St. Stephen's Green / Ranelagh border)
# North: 53.362 (Croke Park, Mountjoy, Phibsborough, Parnell Square)
MIN_LON, MAX_LON = -6.295, -6.220
MIN_LAT, MAX_LAT = 53.330, 53.362

def in_city_centre(coords):
    if not coords:
        return False
    if isinstance(coords[0], (int, float)):
        return MIN_LON <= coords[0] <= MAX_LON and MIN_LAT <= coords[1] <= MAX_LAT
    for pt in coords:
        if isinstance(pt[0], (int, float)):
            if MIN_LON <= pt[0] <= MAX_LON and MIN_LAT <= pt[1] <= MAX_LAT:
                return True
        elif isinstance(pt[0], list):
            if in_city_centre(pt):
                return True
    return False

def get_centroid(geom):
    coords = geom.get("coordinates", [])
    if not coords:
        return None, None
    gtype = geom.get("type")
    ring = coords[0] if gtype == "Polygon" else (coords[0][0] if gtype == "MultiPolygon" and coords[0] else [])
    if ring and isinstance(ring[0], list):
        clon = sum(pt[0] for pt in ring) / len(ring)
        clat = sum(pt[1] for pt in ring) / len(ring)
        return clon, clat
    return None, None

def process_city_centre():
    print("=== Processing Dublin City Centre Datasets ===")

    # 1. BUILDINGS
    bld_path = RAW_DIR / "dublin_buildings.geojson"
    bld_bak = RAW_DIR / "dublin_buildings_all.geojson.bak"
    if not bld_bak.exists() and bld_path.exists():
        shutil.copy2(bld_path, bld_bak)
        print(f"Backed up all buildings to {bld_bak.name}")

    print("Filtering buildings to City Centre...")
    with open(bld_path, "r", encoding="utf-8") as f:
        bld_data = json.load(f)

    cc_bld_features = []
    for f in bld_data.get("features", []):
        p = f.get("properties", {})
        clon = p.get("centroid_lon")
        clat = p.get("centroid_lat")
        if clon is None or clat is None:
            clon, clat = get_centroid(f.get("geometry", {}))
        
        if clon and clat and MIN_LON <= clon <= MAX_LON and MIN_LAT <= clat <= MAX_LAT:
            # Ensure City Centre properties
            p["planning_authority"] = "Dublin City Council"
            p["source_dataset"] = "Dublin City Centre Cadastre (DCC / OSM)"
            cc_bld_features.append(f)

    bld_data["features"] = cc_bld_features
    with open(bld_path, "w", encoding="utf-8") as f:
        json.dump(bld_data, f)
    print(f"Saved {len(cc_bld_features)} City Centre buildings to {bld_path.name}")

    # 2. ROADS
    roads_path = RAW_DIR / "dublin_roads.geojson"
    roads_bak = RAW_DIR / "dublin_roads_all.geojson.bak"
    if not roads_bak.exists() and roads_path.exists():
        shutil.copy2(roads_path, roads_bak)

    print("Filtering roads to City Centre...")
    with open(roads_path, "r", encoding="utf-8") as f:
        roads_data = json.load(f)

    cc_roads_features = [r for r in roads_data.get("features", []) if in_city_centre(r.get("geometry", {}).get("coordinates", []))]
    roads_data["features"] = cc_roads_features
    with open(roads_path, "w", encoding="utf-8") as f:
        json.dump(roads_data, f)
    print(f"Saved {len(cc_roads_features)} City Centre roads to {roads_path.name}")

    # 3. WATERWAYS
    water_path = RAW_DIR / "dublin_water.geojson"
    if water_path.exists():
        with open(water_path, "r", encoding="utf-8") as f:
            water_data = json.load(f)
        cc_water_features = [w for w in water_data.get("features", []) if in_city_centre(w.get("geometry", {}).get("coordinates", []))]
        water_data["features"] = cc_water_features
        with open(water_path, "w", encoding="utf-8") as f:
            json.dump(water_data, f)
        print(f"Saved {len(cc_water_features)} City Centre water features to {water_path.name}")

    # 4. PARKS
    parks_path = RAW_DIR / "dublin_parks.geojson"
    if parks_path.exists():
        with open(parks_path, "r", encoding="utf-8") as f:
            parks_data = json.load(f)
        cc_parks_features = [p for p in parks_data.get("features", []) if in_city_centre(p.get("geometry", {}).get("coordinates", []))]
        parks_data["features"] = cc_parks_features
        with open(parks_path, "w", encoding="utf-8") as f:
            json.dump(parks_data, f)
        print(f"Saved {len(cc_parks_features)} City Centre parks to {parks_path.name}")

if __name__ == "__main__":
    process_city_centre()

