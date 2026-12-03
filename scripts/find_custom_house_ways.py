import json

with open('data/sourced/osm_building_ways_dublin_region.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total elements: {len(data.get('elements', []))}")
custom_ways = []
for el in data.get('elements', []):
    if el.get('type') == 'way' and 'geometry' in el:
        lons = [p['lon'] for p in el['geometry']]
        lats = [p['lat'] for p in el['geometry']]
        if min(lons) >= -6.2550 and max(lons) <= -6.2515 and min(lats) >= 53.3480 and max(lats) <= 53.3496:
            custom_ways.append((el.get('id'), el.get('tags', {}).get('name'), len(el['geometry']), min(lons), max(lons), min(lats), max(lats)))

print(f"Ways inside Custom House perimeter: {len(custom_ways)}")
for w in custom_ways:
    print(w)

