import sqlite3
import json

db = sqlite3.connect('data/processed/osm_buildings.sqlite')
cursor = db.cursor()

# Query all buildings in a slightly wider box: -6.276 to -6.272, lat 53.3450 to 53.3468
rows = cursor.execute("""
    SELECT b.osm_id, b.properties_json, b.geometry_json, r.min_lon, r.max_lon, r.min_lat, r.max_lat
    FROM building_bounds r
    JOIN buildings b ON b.osm_id = r.osm_id
    WHERE r.max_lon >= -6.2755 AND r.min_lon <= -6.2730
      AND r.max_lat >= 53.3452 AND r.min_lat <= 53.3468
""").fetchall()

print(f"Total buildings in Four Courts block: {len(rows)}")
for r in rows:
    osm_id = r[0]
    p = json.loads(r[1])
    g = json.loads(r[2])
    print(f"OSM ID: {osm_id}, Name: {p.get('name')}, BBox: [{r[3]:.6f}, {r[5]:.6f}, {r[4]:.6f}, {r[6]:.6f}]")
    print(f"  Building type: {p.get('building')}, Coords count: {len(g.get('coordinates', [[]])[0]) if g.get('type') == 'Polygon' else len(g.get('coordinates', []))}")
