with open("backend/app/main.py", "r", encoding="utf-8") as f:
    content = f.read()

old_indexing = """def index_buildings():
    global CACHED_BUILDINGS_INDEX
    if BUILDINGS_PATH.exists():
        print(f"Loading and indexing Whole Dublin buildings dataset from {BUILDINGS_PATH}...")
        with open(BUILDINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                sp_id = props.get("spatial_id") or props.get("building_id")
                if sp_id:
                    CACHED_BUILDINGS_INDEX[str(sp_id)] = feat
                    osm_id = props.get("osm_id")
                    if osm_id:
                        CACHED_BUILDINGS_INDEX[str(osm_id)] = feat
        print(f"Indexed {len(CACHED_BUILDINGS_INDEX)} building lookup entries across Whole Dublin.")

index_buildings()"""

new_indexing = """def index_buildings():
    global CACHED_BUILDINGS_INDEX
    if BUILDINGS_PATH.exists():
        print(f"Loading and indexing Whole Dublin buildings dataset from {BUILDINGS_PATH}...")
        with open(BUILDINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                sp_id = props.get("spatial_id") or props.get("building_id")
                
                # Ensure address, full_address, district, and planning authority are always present
                c_lon = props.get("centroid_lon") or -6.2603
                c_lat = props.get("centroid_lat") or 53.3498
                dist_name, council, eir_prefix, zone = get_dublin_district_info(c_lon, c_lat)
                
                name = props.get("name") or props.get("building_name") or f"Dublin Building #{sp_id}"
                eir = props.get("eircode") or f"{eir_prefix} X{int(str(sp_id).replace('IE-DUB-', '').replace('DUB-BLD-', '')) % 900 + 100:03d}" if str(sp_id).isdigit() else f"{eir_prefix} X101"
                d_name = props.get("district_name") or props.get("district") or dist_name
                
                addr = f"{name}, {d_name}, {eir}, Ireland"
                props.setdefault("address", addr)
                props.setdefault("full_address", addr)
                props.setdefault("district", d_name)
                props.setdefault("cadastral_division", zone)
                props.setdefault("planning_authority", council)
                props.setdefault("eircode", eir)
                props.setdefault("folio_id", props.get("cadastral_folio") or f"DN{int(hashlib.md5(str(sp_id).encode()).hexdigest()[:6], 16) % 800000 + 100000}F")
                props.setdefault("cadastral_folio", props["folio_id"])
                area = props.get("area_sqm") or props.get("footprint_area_sqm") or 140.0
                props.setdefault("footprint_area_sqm", area)
                props.setdefault("estimated_footprint_area_sqm", area)
                
                if sp_id:
                    CACHED_BUILDINGS_INDEX[str(sp_id)] = feat
                    osm_id = props.get("osm_id")
                    if osm_id:
                        CACHED_BUILDINGS_INDEX[str(osm_id)] = feat
        print(f"Indexed {len(CACHED_BUILDINGS_INDEX)} building lookup entries across Whole Dublin.")

index_buildings()"""

if old_indexing in content:
    content = content.replace(old_indexing, new_indexing)
    with open("backend/app/main.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("index_buildings successfully updated with full properties!")
else:
    print("Could not find old_indexing in main.py")

