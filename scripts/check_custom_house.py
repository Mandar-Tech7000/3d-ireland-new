import sqlite3
import json

db = sqlite3.connect('data/processed/osm_buildings.sqlite')
cursor = db.cursor()

# Custom House Quay is around lon -6.2533, lat 53.3486
rows = cursor.execute("""
    SELECT b.osm_id, b.properties_json, b.geometry_json, r.min_lon, r.max_lon, r.min_lat, r.max_lat
    FROM building_bounds r
    JOIN buildings b ON b.osm_id = r.osm_id
    WHERE r.max_lon >= -6.2545 AND r.min_lon <= -6.2520
      AND r.max_lat >= 53.3475 AND r.min_lat <= 53.3500
""").fetchall()

print(f"Buildings near Custom House Quay: {len(rows)}")
for r in rows:
    osm_id = r[0]
    p = json.loads(r[1])
    g = json.loads(r[2])
    print(f"OSM ID: {osm_id}, Name: {p.get('name')}, BBox: [{r[3]:.6f}, {r[5]:.6f}, {r[4]:.6f}, {r[6]:.6f}]")
