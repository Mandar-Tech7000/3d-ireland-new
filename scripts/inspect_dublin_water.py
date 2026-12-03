import json

with open('data/raw/dublin_water.geojson', 'r', encoding='utf-8') as f:
    wdata = json.load(f)

print(f"Features in dublin_water.geojson: {len(wdata['features'])}")
for idx, feat in enumerate(wdata['features']):
    p = feat.get('properties', {})
    g = feat.get('geometry', {})
    print(f"\nWater feature #{idx}: {p}")
    print(f"  Geom type: {g.get('type')}")
    coords = g.get('coordinates', [])
    if g.get('type') == 'Polygon':
        ring = coords[0]
        lons = [pt[0] for pt in ring]
        lats = [pt[1] for pt in ring]
        print(f"  Points: {len(ring)}, Lon: [{min(lons):.6f}, {max(lons):.6f}], Lat: [{min(lats):.6f}, {max(lats):.6f}]")
    elif g.get('type') == 'MultiPolygon':
        for p_idx, poly in enumerate(coords):
            ring = poly[0]
            lons = [pt[0] for pt in ring]
            lats = [pt[1] for pt in ring]
            print(f"  Poly {p_idx} Points: {len(ring)}, Lon: [{min(lons):.6f}, {max(lons):.6f}], Lat: [{min(lats):.6f}, {max(lats):.6f}]")

