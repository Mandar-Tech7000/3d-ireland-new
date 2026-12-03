import sqlite3
import json
import re

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')

def point_in_poly(x, y, poly):
    n = len(poly)
    inside = False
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

def dist_to_centroid(x, y, min_lon, max_lon, min_lat, max_lat):
    cx = (min_lon + max_lon) / 2.0
    cy = (min_lat + max_lat) / 2.0
    return (x - cx)**2 + (y - cy)**2

def find_osm_building_at_point(lon: float, lat: float):
    for tol in [0.0002, 0.0006, 0.0018]:
        rows = conn.execute("""
            SELECT b.osm_id, b.properties_json, b.geometry_json, r.min_lon, r.max_lon, r.min_lat, r.max_lat
            FROM building_bounds r
            JOIN buildings b ON b.osm_id = r.osm_id
            WHERE r.min_lon <= ? AND r.max_lon >= ?
              AND r.min_lat <= ? AND r.max_lat >= ?
        """, (lon + tol, lon - tol, lat + tol, lat - tol)).fetchall()
        
        if not rows:
            continue
            
        # Point in poly
        for osm_id, p_json, g_json, min_lon, max_lon, min_lat, max_lat in rows:
            geom = json.loads(g_json)
            if geom.get('type') == 'Polygon':
                ring = geom['coordinates'][0]
                if point_in_poly(lon, lat, ring):
                    return osm_id, json.loads(p_json), geom
            elif geom.get('type') == 'MultiPolygon':
                for poly in geom['coordinates']:
                    if point_in_poly(lon, lat, poly[0]):
                        return osm_id, json.loads(p_json), geom
                        
        # Nearest candidate
        best = min(rows, key=lambda r: dist_to_centroid(lon, lat, r[3], r[4], r[5], r[6]))
        return best[0], json.loads(best[1]), json.loads(best[2])
    return None

# Test regex for coordinate-based spatial_id
pattern = re.compile(r"^osm-(-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)$")
m = pattern.match("osm--6.39002-53.38501")
print("Regex match:", m.groups() if m else None)
if m:
    lon, lat = float(m.group(1)), float(m.group(2))
    res = find_osm_building_at_point(lon, lat)
    print("Found building:", res[0], res[1].get('addr:street'), res[1].get('addr:housenumber'))
