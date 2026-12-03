import json
import sys
sys.path.insert(0, '.')
from backend.app.main import DUBLIN_LANDMARKS_AND_OFFICES

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bldg_data = json.load(f)

print(f"Total landmarks: {len(DUBLIN_LANDMARKS_AND_OFFICES)}")

real_matches = {}

for lm in DUBLIN_LANDMARKS_AND_OFFICES:
    lid = lm['id']
    lname = lm['name'].lower()
    lkw = [k.lower() for k in lm.get('keywords', [])]
    l_lon = lm['centroid_lon']
    l_lat = lm['centroid_lat']
    
    best_feat = None
    best_dist = 1e9
    
    # 1. Search by exact osm_id match
    for feat in bldg_data['features']:
        p = feat.get('properties', {})
        if str(p.get('osm_id')) == str(lm.get('osm_id')) or str(p.get('spatial_id')) == str(lm.get('spatial_id')):
            best_feat = feat
            break
            
    # 2. Search by name & proximity
    if not best_feat:
        for feat in bldg_data['features']:
            p = feat.get('properties', {})
            fn = (p.get('name') or p.get('building_name') or '').lower()
            if any(k in fn for k in lkw if len(k) > 3) or (fn and any(fn in k for k in lkw)):
                c_lon = p.get('centroid_lon') or -6.26
                c_lat = p.get('centroid_lat') or 53.34
                d = (c_lon - l_lon)**2 + (c_lat - l_lat)**2
                if d < best_dist and d < 0.0001: # Within ~100m
                    best_dist = d
                    best_feat = feat
                    
    # 3. Search closest building polygon within 40m
    if not best_feat:
        for feat in bldg_data['features']:
            p = feat.get('properties', {})
            c_lon = p.get('centroid_lon') or -6.26
            c_lat = p.get('centroid_lat') or 53.34
            d = (c_lon - l_lon)**2 + (c_lat - l_lat)**2
            if d < best_dist and d < 0.00002: # Within ~40m
                best_dist = d
                best_feat = feat
                
    if best_feat:
        bp = best_feat.get('properties', {})
        bg = best_feat.get('geometry', {})
        print(f"Landmark [{lid}] matched with real building [{bp.get('osm_id')}]: {bp.get('name') or bp.get('building_name')}")
        real_matches[lid] = {
            "osm_id": bp.get('osm_id'),
            "geometry": bg,
            "centroid_lon": bp.get('centroid_lon') or l_lon,
            "centroid_lat": bp.get('centroid_lat') or l_lat,
            "footprint_area_sqm": bp.get('footprint_area_sqm') or bp.get('area_sqm') or lm.get('footprint_area_sqm'),
            "height_m": bp.get('height_m') or lm.get('height_m'),
            "floors": bp.get('floors') or lm.get('floors')
        }
    else:
        print(f"Landmark [{lid}] NO REAL MATCH FOUND (distance > 40m)")

