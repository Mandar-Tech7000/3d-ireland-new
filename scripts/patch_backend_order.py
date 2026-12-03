with open("backend/app/main.py", "r", encoding="utf-8") as f:
    content = f.read()

# Locate index_buildings and helpers
start_idx = content.find("CACHED_BUILDINGS_INDEX = {}")
end_idx = content.find("def format_dublin_osm_building")

print(f"Indices: start={start_idx}, end={end_idx}")

helpers_block = content[start_idx:end_idx]

reordered_code = """CACHED_BUILDINGS_INDEX = {}

# ----------------- Authentic Dublin Road & Spatial Index ----------------- #
NAMED_ROADS_INDEX = []

def _init_road_index():
    global NAMED_ROADS_INDEX
    if NAMED_ROADS_INDEX:
        return
    if not ROADS_PATH.exists():
        return
    try:
        with open(ROADS_PATH, "r", encoding="utf-8") as rf:
            roads_data = json.load(rf).get("features", [])
        street_words = ["road", "street", "avenue", "lane", "drive", "way", "park", "crescent", "boulevard", "grove", "walk", "court", "terrace", "place", "quay", "square", "gardens", "close", "rise", "parade", "hill", "green", "view", "cottages"]
        for f in roads_data:
            n = f.get("properties", {}).get("name", "").strip()
            if not n or n.startswith("Dublin Road "):
                continue
            nl = n.lower()
            if any(w in nl for w in street_words):
                geom = f.get("geometry", {})
                coords = geom.get("coordinates", [])
                if coords:
                    if geom.get("type") == "LineString":
                        mid = coords[len(coords) // 2]
                        NAMED_ROADS_INDEX.append((n, mid[0], mid[1]))
                    elif geom.get("type") == "MultiLineString" and coords[0]:
                        mid = coords[0][len(coords[0]) // 2]
                        NAMED_ROADS_INDEX.append((n, mid[0], mid[1]))
    except Exception as ex:
        print(f"Error initializing road index: {ex}")

_init_road_index()

def point_in_poly(x: float, y: float, poly: list) -> bool:
    n = len(poly)
    inside = False
    if n < 3:
        return False
    p1x, p1y = poly[0]
    for i in range(n + 1):
        p2x, p2y = poly[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside

def dist_to_centroid(x: float, y: float, min_lon: float, max_lon: float, min_lat: float, max_lat: float) -> float:
    cx = (min_lon + max_lon) / 2.0
    cy = (min_lat + max_lat) / 2.0
    return (x - cx)**2 + (y - cy)**2

def calculate_polygon_area_sqm(ring: list, lat_deg: float) -> float:
    if not ring or len(ring) < 3:
        return 120.0
    lat_m = 111320.0
    lon_m = 111320.0 * math.cos(math.radians(lat_deg))
    n = len(ring)
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        xi, yi = ring[i][0] * lon_m, ring[i][1] * lat_m
        xj, yj = ring[j][0] * lon_m, ring[j][1] * lat_m
        area += (xi * yj) - (xj * yi)
    return round(abs(area) / 2.0, 1)

def get_dublin_district_info(lon: float, lat: float):
    if lat >= 53.40:
        if lon >= -6.23:
            return "Malahide / Portmarnock", "Fingal County Council", "K36", "Fingal & Dublin Coast Cadastral Zone"
        elif lon >= -6.30:
            return "Swords", "Fingal County Council", "K67", "Fingal North Cadastral Zone"
        else:
            return "North County Dublin", "Fingal County Council", "K67", "Fingal Rural Cadastral Zone"
    elif lat >= 53.365 and lon <= -6.32:
        return "Blanchardstown, Dublin 15", "Fingal County Council", "D15", "Dublin 15 West Cadastral Zone"
    elif lat >= 53.38 and lon >= -6.16:
        return "Howth / Sutton, Dublin 13", "Fingal County Council", "D13", "Howth Peninsula Cadastral Zone"
    elif lat >= 53.36 and lon >= -6.22:
        return "Clontarf / Raheny, Dublin 3", "Dublin City Council", "D03", "Dublin North East Cadastral Zone"
    elif lat >= 53.36 and -6.29 <= lon <= -6.23:
        return "Glasnevin / Drumcondra, Dublin 9", "Dublin City Council", "D09", "Dublin North Metro Cadastral Zone"
    elif lat >= 53.36 and lon < -6.29:
        return "Finglas / Cabra, Dublin 11", "Dublin City Council", "D11", "Dublin North West Cadastral Zone"
    elif 53.335 <= lat <= 53.36:
        if lon >= -6.245:
            return "Grand Canal Dock / North Wall (Docklands)", "Dublin City Council", "D01 / D02", "Dublin Docklands SDZ"
        elif -6.275 <= lon < -6.245:
            return "Dublin City Centre", "Dublin City Council", "D02", "Dublin Central Business District"
        else:
            return "Kilmainham / Inchicore, Dublin 8", "Dublin City Council", "D08", "Dublin South West City Zone"
    elif 53.28 <= lat < 53.335:
        if lon <= -6.32:
            return "Tallaght / Clondalkin, Dublin 24", "South Dublin County Council", "D24", "South Dublin Metropolitan District"
        elif -6.32 < lon <= -6.24:
            return "Rathmines / Terenure, Dublin 6", "Dublin City Council", "D06", "Dublin South Urban Cadastral Zone"
        elif lon > -6.24:
            return "Ballsbridge / Donnybrook, Dublin 4", "Dublin City Council", "D04", "Ballsbridge & South East Division"
    elif lat < 53.28:
        if lon >= -6.19:
            return "Dún Laoghaire / Dalkey", "Dún Laoghaire-Rathdown County Council", "A96", "DLR Coastal Cadastral District"
        else:
            return "Sandyford / Carrickmines, Dublin 18", "Dún Laoghaire-Rathdown County Council", "D18", "DLR South Metropolitan Zone"
    return "Dublin Metropolitan Area", "Dublin Local Authority", "D02", "Dublin Metropolitan Division"

def find_nearest_dublin_road(lon: float, lat: float) -> str:
    if not NAMED_ROADS_INDEX:
        return ""
    best_name = ""
    best_d = 1e9
    for name, rlon, rlat in NAMED_ROADS_INDEX:
        d = (lon - rlon)**2 + (lat - rlat)**2
        if d < best_d:
            best_d = d
            best_name = name
    return best_name

def index_buildings():
    global CACHED_BUILDINGS_INDEX
    if BUILDINGS_PATH.exists():
        print(f"Loading and indexing Whole Dublin buildings dataset from {BUILDINGS_PATH}...")
        with open(BUILDINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                sp_id = props.get("spatial_id") or props.get("building_id")
                
                c_lon = props.get("centroid_lon") or -6.2603
                c_lat = props.get("centroid_lat") or 53.3498
                dist_name, council, eir_prefix, zone = get_dublin_district_info(c_lon, c_lat)
                
                name = props.get("name") or props.get("building_name") or f"Dublin Building #{sp_id}"
                eir = props.get("eircode") or f"{eir_prefix} X101"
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

index_buildings()

"""

content = content[:start_idx] + reordered_code + content[end_idx:]

with open("backend/app/main.py", "w", encoding="utf-8") as f:
    f.write(content)

print("backend/app/main.py reordered and updated successfully!")

