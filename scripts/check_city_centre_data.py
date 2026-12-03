import json

with open("data/raw/dublin_buildings.geojson", "r", encoding="utf-8") as f:
    d = json.load(f)

feats = d.get("features", [])
print(f"Total buildings in dublin_buildings.geojson: {len(feats)}")

# Define Dublin City Centre bounding box:
# West: -6.295 (Heuston / Royal Hospital / Guinness / Phoenix Park edge)
# East: -6.220 (Point Square / 3Arena / Silicon Docks / Grand Canal Dock)
# South: 53.330 (Grand Canal / Portobello / Ranelagh border)
# North: 53.362 (Croke Park / Mountjoy / Phibsborough edge)
MIN_LON, MAX_LON = -6.295, -6.220
MIN_LAT, MAX_LAT = 53.330, 53.362

city_centre_feats = []
districts = {}

for f in feats:
    p = f.get("properties", {})
    clon = p.get("centroid_lon")
    clat = p.get("centroid_lat")
    if clon is None or clat is None:
        geom = f.get("geometry", {})
        coords = geom.get("coordinates", [])
        ring = coords[0] if geom.get("type") == "Polygon" else (coords[0][0] if coords else [])
        if ring:
            clon = sum(pt[0] for pt in ring) / len(ring)
            clat = sum(pt[1] for pt in ring) / len(ring)

    if clon and clat:
        if MIN_LON <= clon <= MAX_LON and MIN_LAT <= clat <= MAX_LAT:
            city_centre_feats.append(f)
            dist = p.get("district") or p.get("district_name") or "City Centre"
            districts[dist] = districts.get(dist, 0) + 1

print(f"Buildings inside Dublin City Centre bounds ({MIN_LON} to {MAX_LON}, {MIN_LAT} to {MAX_LAT}): {len(city_centre_feats)}")
print("Districts inside City Centre:")
for dist, cnt in sorted(districts.items(), key=lambda x: -x[1])[:10]:
    print(f"  {dist}: {cnt}")

