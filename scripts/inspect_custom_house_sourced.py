import json

with open('data/sourced/osm_building_ways_dublin_region.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total elements: {len(data.get('elements', []))}")
for el in data.get('elements', []):
    tags = el.get('tags', {})
    name = tags.get('name', '')
    if 'custom house' in name.lower() or el.get('id') == 610966 or 'four courts' in name.lower():
        print("Found:", el.get('type'), el.get('id'), name, tags.get('building'))
        if 'geometry' in el:
            print("  Geometry vertices:", len(el['geometry']))
            pts = [[p['lon'], p['lat']] for p in el['geometry']]
            print("  Sample pts:", pts[:3])
            lons = [p[0] for p in pts]
            lats = [p[1] for p in pts]
            print(f"  BBox: Lon [{min(lons):.6f}, {max(lons):.6f}], Lat [{min(lats):.6f}, {max(lats):.6f}]")

