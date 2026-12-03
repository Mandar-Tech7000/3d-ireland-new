import json

with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    d = json.load(f)

print(f"Features: {len(d['features'])}")
categories = {}
for feat in d['features']:
    p = feat.get('properties', {})
    cat = p.get('category', 'unknown')
    categories[cat] = categories.get(cat, 0) + 1

for cat, count in categories.items():
    print(f"  Category {cat}: {count} features")
