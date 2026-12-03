import json

with open('data/sourced/dcc_telecom_ducts_indicative.geojson', 'r', encoding='utf-8') as f:
    d = json.load(f)

print("Telecom ducts features:", len(d.get('features', [])))
if d.get('features'):
    print("Sample props:", d['features'][0].get('properties'))
