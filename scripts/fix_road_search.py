with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

old_block = '''    # 3. Third priority: Roads / Streets matching
    if len(results) < 15 and NAMED_ROADS_INDEX:
        for r in NAMED_ROADS_INDEX:
            rname = r.get("name")
            if rname and q_clean in rname.lower():
                r_id = f"road-{r.get('id')}"
                if r_id in seen_ids:
                    continue
                seen_ids.add(r_id)
                results.append({
                    "id": r_id,
                    "osm_id": None,
                    "spatial_id": r_id,
                    "name": f"{rname} (Dublin Corridor)",
                    "badge": "Street / Highway",
                    "category": "Road Corridor",
                    "street": rname,
                    "address": f"{rname}, Dublin, Ireland",
                    "full_address": f"{rname}, Dublin, Ireland",
                    "district": "Dublin Metropolitan Region",
                    "planning_authority": "Dublin City Council / TII",
                    "eircode": "Dublin",
                    "cadastral_folio": "Statutory Highway",
                    "floors": 1,
                    "levels": 1,
                    "height_m": 0.0,
                    "render_height_m": 0.0,
                    "footprint_area_sqm": 0.0,
                    "centroid_lon": r["lon"],
                    "centroid_lat": r["lat"],
                    "geometry": _make_rect_poly(r["lon"], r["lat"], 0.0006, 0.0003)
                })
                if len(results) >= 15:
                    break'''

new_block = '''    # 3. Third priority: Roads / Streets matching
    if len(results) < 15 and NAMED_ROADS_INDEX:
        for r in NAMED_ROADS_INDEX:
            rname, rlon, rlat = r[0], r[1], r[2]
            if rname and q_clean in rname.lower():
                r_id = f"road-{rname.lower().replace(' ', '-')}"
                if r_id in seen_ids:
                    continue
                seen_ids.add(r_id)
                results.append({
                    "id": r_id,
                    "osm_id": None,
                    "spatial_id": r_id,
                    "name": f"{rname} (Dublin Corridor)",
                    "badge": "Street / Corridor",
                    "category": "Road Corridor",
                    "street": rname,
                    "address": f"{rname}, Dublin, Ireland",
                    "full_address": f"{rname}, Dublin, Ireland",
                    "district": "Dublin Metropolitan Region",
                    "planning_authority": "Dublin City Council / TII",
                    "eircode": "Dublin",
                    "cadastral_folio": "Statutory Highway",
                    "floors": 1,
                    "levels": 1,
                    "height_m": 0.0,
                    "render_height_m": 0.0,
                    "footprint_area_sqm": 0.0,
                    "centroid_lon": rlon,
                    "centroid_lat": rlat,
                    "geometry": _make_rect_poly(rlon, rlat, 0.0006, 0.0003)
                })
                if len(results) >= 15:
                    break'''

if old_block in text:
    text = text.replace(old_block, new_block)
    with open('backend/app/main.py', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Road tuple search logic fixed successfully!")
else:
    print("Could not find old_block in text.")
