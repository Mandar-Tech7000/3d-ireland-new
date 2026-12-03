import json

with open('data/raw/dublin_roads.geojson', 'r', encoding='utf-8') as f:
    roads_data = json.load(f)

quay_names = [
    "Wolfe Tone Quay", "Ellis Quay", "Arran Quay", "Inns Quay", 
    "Upper Ormond Quay", "Ormond Quay Upper", "Lower Ormond Quay", "Ormond Quay Lower", 
    "Bachelors Walk", "Eden Quay", "Custom House Quay", "North Wall Quay",
    "Victoria Quay", "Ushers Island", "Usher's Island", "Ushers Quay", "Usher's Quay", 
    "Merchants Quay", "Wood Quay", "Essex Quay", "Wellington Quay", 
    "Crampton Quay", "Aston Quay", "Burgh Quay", "George's Quay", 
    "City Quay", "Sir John Rogerson's Quay"
]

found_quays = {}
for feat in roads_data['features']:
    p = feat.get('properties', {})
    n = p.get('name', '')
    for qn in quay_names:
        if qn.lower() == n.lower() or qn.lower() in n.lower():
            g = feat.get('geometry', {})
            coords = g.get('coordinates', [])
            if coords:
                found_quays[n] = coords
                break

print(f"Found {len(found_quays)} quays in dublin_roads.geojson:")
for name in sorted(found_quays.keys()):
    pts = found_quays[name]
    lons = [p[0] for p in pts]
    lats = [p[1] for p in pts]
    print(f"  {name}: {len(pts)} pts | Lon: [{min(lons):.5f}, {max(lons):.5f}] | Lat: [{min(lats):.5f}, {max(lats):.5f}]")

