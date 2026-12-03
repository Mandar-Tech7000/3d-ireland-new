import re
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
MAIN_PATH = BASE_DIR / "backend" / "app" / "main.py"

with open(MAIN_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Read LANDMARKS_CODE
from patch_backend_search import LANDMARKS_CODE

# Insert LANDMARKS_CODE before _find_building_feature
target_str = "def _find_building_feature(spatial_id: str):"
if LANDMARKS_CODE.strip() not in content:
    content = content.replace(target_str, f"{LANDMARKS_CODE}\n\n{target_str}")

# Update _find_building_feature to check DUBLIN_LANDMARKS_AND_OFFICES
find_old = '''def _find_building_feature(spatial_id: str):
    feat = CACHED_BUILDINGS_INDEX.get(spatial_id)
    if feat:
        return feat
    sp_lower = spatial_id.lower().strip()
    for k, v in CACHED_BUILDINGS_INDEX.items():
        if k.lower() == sp_lower or sp_lower in k.lower():
            return v'''

find_new = '''def _find_building_feature(spatial_id: str):
    feat = CACHED_BUILDINGS_INDEX.get(spatial_id)
    if feat:
        return feat
    sp_lower = spatial_id.lower().strip()

    # Check curated landmarks
    for lm in DUBLIN_LANDMARKS_AND_OFFICES:
        if lm["id"] == spatial_id or str(lm["osm_id"]) == spatial_id or lm["id"].lower() == sp_lower or sp_lower in lm["name"].lower():
            f = {
                "type": "Feature",
                "id": lm["osm_id"],
                "properties": {**lm},
                "geometry": lm["geometry"]
            }
            CACHED_BUILDINGS_INDEX[spatial_id] = f
            CACHED_BUILDINGS_INDEX[str(lm["osm_id"])] = f
            return f

    for k, v in CACHED_BUILDINGS_INDEX.items():
        if k.lower() == sp_lower or sp_lower in k.lower():
            return v'''

if find_old in content:
    content = content.replace(find_old, find_new)

# Add /api/search endpoint before @app.get("/api/buildings")
search_endpoint_code = '''
@app.get("/api/search")
def search_dublin(q: str = Query("", description="Search term")):
    if not q or not q.strip():
        return {"query": q, "count": 0, "results": []}

    q_clean = q.strip().lower()
    results = []
    seen_ids = set()

    # 1. First priority: Curated Dublin Corporate Headquarters & Landmarks
    for lm in DUBLIN_LANDMARKS_AND_OFFICES:
        match = False
        if q_clean in lm["name"].lower() or any(kw in q_clean or q_clean in kw for kw in lm["keywords"]):
            match = True
        elif q_clean in lm["address"].lower() or q_clean in lm["eircode"].lower().replace(" ", ""):
            match = True
        
        if match and lm["id"] not in seen_ids:
            seen_ids.add(lm["id"])
            seen_ids.add(str(lm["osm_id"]))
            results.append({
                "id": str(lm["osm_id"]),
                "osm_id": lm["osm_id"],
                "spatial_id": str(lm["osm_id"]),
                "name": lm["name"],
                "badge": lm["badge"],
                "category": lm["category"],
                "street": lm["street"],
                "address": lm["address"],
                "full_address": lm["full_address"],
                "district": lm["district"],
                "planning_authority": lm["planning_authority"],
                "eircode": lm["eircode"],
                "cadastral_folio": lm["cadastral_folio"],
                "floors": lm["floors"],
                "levels": lm["levels"],
                "height_m": lm["height_m"],
                "render_height_m": lm["render_height_m"],
                "footprint_area_sqm": lm["footprint_area_sqm"],
                "centroid_lon": lm["centroid_lon"],
                "centroid_lat": lm["centroid_lat"],
                "geometry": lm["geometry"]
            })

    # 2. Second priority: Query SQLite osm_buildings database for matching names/offices/streets
    if OSM_BUILDINGS_INDEX_PATH.exists() and len(results) < 15:
        database_uri = f"file:{OSM_BUILDINGS_INDEX_PATH.resolve().as_posix()}?mode=ro"
        with OSM_BUILDINGS_DB_LOCK:
            global OSM_BUILDINGS_DB
            if OSM_BUILDINGS_DB is None:
                OSM_BUILDINGS_DB = sqlite3.connect(database_uri, uri=True, timeout=5, check_same_thread=False)
                OSM_BUILDINGS_DB.execute("PRAGMA query_only=ON")
                OSM_BUILDINGS_DB.execute("PRAGMA cache_size=-200000")
                OSM_BUILDINGS_DB.execute("PRAGMA mmap_size=536870912")

            terms = [t for t in q_clean.split() if len(t) >= 2]
            if terms:
                like_sql = " AND ".join(["properties_json LIKE ?" for _ in terms])
                params = [f"%{t}%" for t in terms]
                sql = f"SELECT osm_id, properties_json, geometry_json FROM buildings WHERE {like_sql} LIMIT 25"
                try:
                    rows = OSM_BUILDINGS_DB.execute(sql, params).fetchall()
                    for osm_id, pj, gj in rows:
                        if str(osm_id) in seen_ids:
                            continue
                        seen_ids.add(str(osm_id))
                        props = json.loads(pj)
                        geom = json.loads(gj)
                        b_lon, b_lat = -6.2603, 53.3498
                        if geom.get("coordinates"):
                            coords = geom["coordinates"][0] if geom.get("type") == "Polygon" else geom["coordinates"][0][0]
                            if coords:
                                b_lon = sum(p[0] for p in coords) / len(coords)
                                b_lat = sum(p[1] for p in coords) / len(coords)
                        formatted = format_dublin_osm_building(osm_id, props, geom, b_lon, b_lat)
                        f_props = formatted.get("properties", {})
                        
                        btype = (props.get("building") or "commercial").replace("_", " ").title()
                        badge = "Commercial Office" if "office" in str(props).lower() else btype
                        
                        results.append({
                            "id": str(osm_id),
                            "osm_id": osm_id,
                            "spatial_id": str(osm_id),
                            "name": f_props.get("name") or f_props.get("building_name"),
                            "badge": badge,
                            "category": btype,
                            "street": f_props.get("street"),
                            "address": f_props.get("address"),
                            "full_address": f_props.get("full_address"),
                            "district": f_props.get("district"),
                            "planning_authority": f_props.get("planning_authority"),
                            "eircode": f_props.get("eircode"),
                            "cadastral_folio": f_props.get("cadastral_folio"),
                            "floors": f_props.get("floors", 3),
                            "levels": f_props.get("levels", 3),
                            "height_m": f_props.get("height_m", 10.0),
                            "render_height_m": f_props.get("render_height_m", 10.0),
                            "footprint_area_sqm": f_props.get("footprint_area_sqm", 450.0),
                            "centroid_lon": round(b_lon, 6),
                            "centroid_lat": round(b_lat, 6),
                            "geometry": geom
                        })
                        if len(results) >= 15:
                            break
                except Exception as ex:
                    print("Error during SQLite search:", ex)

    # 3. Third priority: Roads / Streets matching
    if len(results) < 15 and DUBLIN_ROADS_INDEX:
        for r in DUBLIN_ROADS_INDEX:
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
                    break

    return {
        "query": q,
        "count": len(results),
        "results": results[:15]
    }
'''

if "/api/search" not in content:
    target_app_buildings = '@app.get("/api/buildings")'
    content = content.replace(target_app_buildings, f"{search_endpoint_code}\n\n{target_app_buildings}")

# Ensure Query is imported from fastapi
if "Query" not in content:
    content = content.replace("from fastapi import FastAPI, HTTPException, Request, Response",
                              "from fastapi import FastAPI, HTTPException, Request, Response, Query")

with open(MAIN_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully patched backend/app/main.py with landmarks and /api/search!")
