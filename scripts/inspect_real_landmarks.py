import json

with open('data/raw/buildings/city_centre_raw.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for el in data.get('elements', []):
    if el.get('id') in [610966, 13871512]:
        tags = el.get('tags', {})
        print(f"ID {el.get('id')}: {tags.get('name')}")
        print("Type:", el.get('type'))
        if 'geometry' in el:
            print("Geometry points:", len(el['geometry']))
            print("First 3 pts:", el['geometry'][:3])
            lons = [p['lon'] for p in el['geometry']]
            lats = [p['lat'] for p in el['geometry']]
            print(f"Lon range: {min(lons)} to {max(lons)}")
            print(f"Lat range: {min(lats)} to {max(lats)}")

