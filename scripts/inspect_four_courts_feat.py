import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

for feat in data['features']:
    p = feat.get('properties', {})
    if p.get('spatial_id') == '999923' or p.get('osm_id') == 999923 or 'Four Courts' in str(p.get('name')):
        print("FOUND FOUR COURTS:")
        print("Properties:", p)
        print("Geometry type:", feat.get('geometry', {}).get('type'))
        print("Coords:", feat.get('geometry', {}).get('coordinates'))

