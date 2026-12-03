import json

with open('data/raw/dublin_roads.geojson', 'r', encoding='utf-8') as f:
    d = json.load(f)

print(f"Total roads in dublin_roads.geojson: {len(d['features'])}")
for f in d['features'][:5]:
    print("Road props:", f['properties'])
