import json

with open('data/raw/dublin_water.geojson', 'r', encoding='utf-8') as f:
    wdata = json.load(f)

liffey = wdata['features'][0]
print("Liffey coordinates:")
for pt in liffey['geometry']['coordinates'][0]:
    print(f"  [{pt[0]}, {pt[1]}],")

