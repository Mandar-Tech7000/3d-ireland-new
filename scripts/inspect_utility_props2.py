import json

with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

for feat in data['features'][100:130]:
    p = feat.get('properties', {})
    print(p.get('id'), "|", p.get('name'), "|", p.get('utility_type'), "|", p.get('operator'))

