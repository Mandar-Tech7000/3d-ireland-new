import json
import math

def calculate_polygon_area_sqm(ring, lat_deg):
    lat_m = 111320.0
    lon_m = 111320.0 * math.cos(math.radians(lat_deg))
    n = len(ring)
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        xi, yi = ring[i][0] * lon_m, ring[i][1] * lat_m
        xj, yj = ring[j][0] * lon_m, ring[j][1] * lat_m
        area += (xi * yj) - (xj * yi)
    return abs(area) / 2.0

# House 8 Coolmine Blvd:
import sqlite3
conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
row = conn.execute("SELECT geometry_json FROM buildings WHERE osm_id = 544712383").fetchone()
geom = json.loads(row[0])
area = calculate_polygon_area_sqm(geom['coordinates'][0], 53.385)
print(f"Calculated area for house 8: {area:.1f} m²")
