import json

# Check dublin_utilities.geojson properties!
with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total utilities: {len(data['features'])}")

sample_names = []
for feat in data['features'][:50]:
    p = feat.get('properties', {})
    sample_names.append((p.get('id'), p.get('name'), p.get('category'), p.get('utility_type'), p.get('street')))

for s in sample_names[:25]:
    print(s)

