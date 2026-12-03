import json

with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    d = json.load(f)

for feat in d.get('features', [])[:10]:
    print("KEYS:", list(feat.get('properties', {}).keys()))
    print("PROPS:", feat.get('properties', {}))
    print("---")
