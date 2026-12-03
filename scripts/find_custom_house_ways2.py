import json

with open('data/raw/buildings/city_centre_raw.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Search for ways with Custom House Quay or Beresford Place or around -6.2533, 53.3486
custom_ways = []
for el in data.get('elements', []):
    tags = el.get('tags', {})
    name = tags.get('name', '')
    if el.get('type') == 'way' and 'geometry' in el:
        lons = [p['lon'] for p in el['geometry']]
        lats = [p['lat'] for p in el['geometry']]
        c_lon = sum(lons) / len(lons)
        c_lat = sum(lats) / len(lats)
        if -6.2550 <= c_lon <= -6.2515 and 53.3480 <= c_lat <= 53.3495:
            custom_ways.append((el.get('id'), name, len(el['geometry']), c_lon, c_lat, tags.get('building')))

print(f"Custom House vicinity ways: {len(custom_ways)}")
for w in custom_ways:
    print(w)

