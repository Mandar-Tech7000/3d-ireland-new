import sqlite3
import json

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
c = conn.cursor()

# Search for Barrow Street or Google in sqlite
c.execute("SELECT osm_id, properties_json, geometry_json FROM buildings WHERE osm_id IN (48894062, 48960865, 110542366)")
for r in c.fetchall():
    print("Found OSM:", r[0], json.loads(r[1]).get('name'), json.loads(r[1]).get('addr:street'))

conn.close()
