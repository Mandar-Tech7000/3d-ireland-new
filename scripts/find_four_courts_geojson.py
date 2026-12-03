import json

# Search in dublin_buildings.geojson
with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total buildings in dublin_buildings.geojson: {len(data['features'])}")

matches = []
for feat in data['features']:
    p = feat.get('properties', {})
    name = (p.get('name') or p.get('building_name') or '')
    street = (p.get('street') or '')
    if 'court' in name.lower() or 'four courts' in name.lower() or 'inns quay' in street.lower() or 'inns quay' in name.lower():
        matches.append((p.get('osm_id'), name, street, p.get('centroid_lon'), p.get('centroid_lat')))

print(f"Matches for 'court' or 'inns quay': {len(matches)}")
for m in matches:
    print(m)

