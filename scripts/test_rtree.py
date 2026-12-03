import sqlite3
import time
import json

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')

# Blanchardstown test point (e.g. Fortlawn or Blanchardstown Shopping Centre)
lon = -6.39
lat = 53.385

t0 = time.time()
rows = conn.execute("""
    SELECT r.osm_id, r.min_lon, r.max_lon, r.min_lat, r.max_lat, b.properties_json
    FROM building_bounds r
    JOIN buildings b ON b.osm_id = r.osm_id
    WHERE r.min_lon <= ? AND r.max_lon >= ?
      AND r.min_lat <= ? AND r.max_lat >= ?
""", (lon + 0.0003, lon - 0.0003, lat + 0.0003, lat - 0.0003)).fetchall()
t1 = time.time()

print(f"Found {len(rows)} buildings in {(t1-t0)*1000:.2f}ms")
for r in rows[:5]:
    props = json.loads(r[5])
    print("OSM ID:", r[0], "Name:", props.get('name'), "Street:", props.get('addr:street'), "House:", props.get('addr:housenumber'), "Building:", props.get('building'))
