import sqlite3
import json

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')

# Test point in Lohunda or Fortlawn
lon, lat = -6.395, 53.382

rows = conn.execute("""
    SELECT b.properties_json
    FROM building_bounds r
    JOIN buildings b ON b.osm_id = r.osm_id
    WHERE r.min_lon <= ? AND r.max_lon >= ?
      AND r.min_lat <= ? AND r.max_lat >= ?
    LIMIT 20
""", (lon + 0.001, lon - 0.001, lat + 0.001, lat - 0.001)).fetchall()

streets = set()
for r in rows:
    p = json.loads(r[0])
    st = p.get('addr:street')
    if st:
        streets.add(st)
print("Found surrounding streets:", streets)
