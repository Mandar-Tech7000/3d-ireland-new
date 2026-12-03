import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bld_data = json.load(f)

print(f"Initial buildings: {len(bld_data['features'])}")

# Check features with synthetic IDs or coords in Liffey
fake_ids = {'999901', '999902', '999920', '999921', '999922', '999923'}

cleaned_features = []
removed = []

for feat in bld_data['features']:
    p = feat.get('properties', {})
    sid = str(p.get('spatial_id') or p.get('osm_id') or p.get('id') or '')
    if sid in fake_ids:
        removed.append((sid, p.get('name')))
        continue
    cleaned_features.append(feat)

print(f"Removed {len(removed)} fake features:")
for r in removed:
    print("  Removed:", r)

print(f"Cleaned buildings count: {len(cleaned_features)}")

# Save backup and cleaned
with open('data/raw/dublin_buildings.geojson', 'w', encoding='utf-8') as f:
    json.dump({"type": "FeatureCollection", "features": cleaned_features}, f)

print("Saved cleaned dublin_buildings.geojson!")

