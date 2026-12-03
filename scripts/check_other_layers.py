import json

MIN_LON, MAX_LON = -6.295, -6.220
MIN_LAT, MAX_LAT = 53.330, 53.362

def in_bounds(coords):
    if not coords:
        return False
    # Check if any coordinate is in bounds
    if isinstance(coords[0], (int, float)):
        return MIN_LON <= coords[0] <= MAX_LON and MIN_LAT <= coords[1] <= MAX_LAT
    for pt in coords:
        if isinstance(pt[0], (int, float)):
            if MIN_LON <= pt[0] <= MAX_LON and MIN_LAT <= pt[1] <= MAX_LAT:
                return True
        elif isinstance(pt[0], list):
            if in_bounds(pt):
                return True
    return False

with open("data/raw/dublin_roads.geojson", "r", encoding="utf-8") as f:
    roads = json.load(f).get("features", [])

cc_roads = [r for r in roads if in_bounds(r.get("geometry", {}).get("coordinates", []))]
print(f"Total roads: {len(roads)} -> City Centre roads: {len(cc_roads)}")

with open("data/raw/dublin_water.geojson", "r", encoding="utf-8") as f:
    water = json.load(f).get("features", [])

cc_water = [w for w in water if in_bounds(w.get("geometry", {}).get("coordinates", []))]
print(f"Total water features: {len(water)} -> City Centre water: {len(cc_water)}")

with open("data/raw/dublin_parks.geojson", "r", encoding="utf-8") as f:
    parks = json.load(f).get("features", [])

cc_parks = [p for p in parks if in_bounds(p.get("geometry", {}).get("coordinates", []))]
print(f"Total parks: {len(parks)} -> City Centre parks: {len(cc_parks)}")

