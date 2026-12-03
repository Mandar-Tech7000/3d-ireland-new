import json
import re

with open('data/raw/dublin_roads.geojson', 'r', encoding='utf-8') as f:
    roads_data = json.load(f)['features']

street_words = ['road', 'street', 'avenue', 'lane', 'drive', 'way', 'park', 'crescent', 'boulevard', 'grove', 'walk', 'court', 'terrace', 'place', 'quay', 'square', 'gardens', 'close', 'rise', 'parade', 'hill', 'green', 'view', 'cottages']

clean = []
for f in roads_data:
    n = f.get('properties', {}).get('name', '').strip()
    if not n:
        continue
    nl = n.lower()
    if any(w in nl for w in street_words) and not n.startswith('Dublin Road '):
        geom = f.get('geometry', {})
        coords = geom.get('coordinates', [])
        if coords:
            if geom.get('type') == 'LineString':
                mid = coords[len(coords) // 2]
                clean.append((n, mid[0], mid[1]))
            elif geom.get('type') == 'MultiLineString':
                mid = coords[0][len(coords[0]) // 2]
                clean.append((n, mid[0], mid[1]))

print(f"Found {len(clean)} actual street names with road suffixes!")
for c in clean[:10]:
    print(" ", c[0])
