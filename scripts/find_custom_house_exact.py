import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

custom_house_cands = []
for feat in data['features']:
    p = feat.get('properties', {})
    clon = p.get('centroid_lon') or 0
    clat = p.get('centroid_lat') or 0
    if -6.2515 <= clon <= -6.2475 and 53.3480 <= clat <= 53.3505:
        custom_house_cands.append((p.get('osm_id'), p.get('name'), clon, clat, feat.get('geometry', {}).get('type')))

print(f"Buildings near Custom House: {len(custom_house_cands)}")
for c in custom_house_cands:
    print(c)

