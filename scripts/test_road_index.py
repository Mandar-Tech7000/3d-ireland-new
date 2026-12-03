import json
import math

with open('data/raw/dublin_roads.geojson', 'r', encoding='utf-8') as f:
    roads_data = json.load(f)['features']

clean_roads = []
for f in roads_data:
    name = f.get('properties', {}).get('name', '')
    if name and not name.startswith('Dublin Road '):
        geom = f.get('geometry', {})
        coords = geom.get('coordinates', [])
        if coords:
            if geom.get('type') == 'LineString':
                # midpoint
                mid = coords[len(coords) // 2]
                clean_roads.append((name, mid[0], mid[1]))
            elif geom.get('type') == 'MultiLineString':
                mid = coords[0][len(coords[0]) // 2]
                clean_roads.append((name, mid[0], mid[1]))

print(f"Indexed {len(clean_roads)} clean named road midpoints.")

def find_nearest_road_name(lon, lat):
    best_name = None
    best_d = 1e9
    for name, rlon, rlat in clean_roads:
        d = (lon - rlon)**2 + (lat - rlat)**2
        if d < best_d:
            best_d = d
            best_name = name
    return best_name, math.sqrt(best_d) * 111320.0

name, d_m = find_nearest_road_name(-6.395, 53.382)
print(f"Nearest road to -6.395, 53.382 is: {name} ({d_m:.1f} meters away)")
