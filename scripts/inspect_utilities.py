import json

with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    d = json.load(f)

print(f"Total utility features in dublin_utilities.geojson: {len(d.get('features', []))}")
for i, feat in enumerate(d.get('features', [])[:15]):
    p = feat.get('properties', {})
    geom = feat.get('geometry', {})
    print(f"#{i+1}: ID={p.get('id') or p.get('spatial_id')}, Type={p.get('utility_type') or p.get('type')}, Name={p.get('name')}, Operator={p.get('operator')}, Depth={p.get('depth_m') or p.get('depth')}, Coords={geom.get('type')}")
