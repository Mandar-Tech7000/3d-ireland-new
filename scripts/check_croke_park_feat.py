import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

for feat in data['features']:
    p = feat.get('properties', {})
    name = (p.get('name') or p.get('building_name') or '').lower()
    if 'croke' in name or 'jones' in str(p.get('street', '')).lower():
        print("Feature in dublin_buildings.geojson:")
        print("  ID:", p.get('spatial_id'), p.get('osm_id'), p.get('name'))
        g = feat.get('geometry', {})
        print("  Type:", g.get('type'))
        if g.get('type') == 'MultiPolygon':
            print("  MultiPolygon parts:", len(g.get('coordinates', [])))
        elif g.get('type') == 'Polygon':
            print("  Polygon points:", len(g.get('coordinates', [[]])[0]))

