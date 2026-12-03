import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

cands = []
for feat in data['features']:
    p = feat.get('properties', {})
    clon = p.get('centroid_lon') or 0
    clat = p.get('centroid_lat') or 0
    if -6.2550 <= clon <= -6.2515 and 53.3480 <= clat <= 53.3495:
        cands.append((p.get('osm_id'), p.get('name'), clon, clat, feat.get('geometry', {}).get('type'), len(feat.get('geometry', {}).get('coordinates', [[]])[0])))

print(f"Buildings at -6.2533, 53.3486: {len(cands)}")
for c in cands:
    print(c)

