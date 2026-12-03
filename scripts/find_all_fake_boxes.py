import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total features: {len(data['features'])}")

fake_features = []
for feat in data['features']:
    p = feat.get('properties', {})
    sid = str(p.get('spatial_id') or p.get('osm_id') or p.get('id') or '')
    if sid.startswith('9999') or sid.startswith('990000') or '999923' in sid or '999922' in sid or '999921' in sid:
        fake_features.append((sid, p.get('name'), feat.get('geometry', {}).get('coordinates')))

print(f"Found {len(fake_features)} synthetic fake landmark boxes in dublin_buildings.geojson:")
for ff in fake_features:
    print(ff[0], ff[1], ff[2])

