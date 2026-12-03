import sqlite3
import json

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
c = conn.cursor()

queries = ['Google', 'Meta', 'Amazon', 'Microsoft', 'Dock', 'Barrow Street', 'Grand Canal', 'Convention Centre', 'Aviva', 'Guinness']
for q in queries:
    c.execute("SELECT osm_id, properties_json, geometry_json FROM buildings WHERE properties_json LIKE ? LIMIT 5", (f'%{q}%',))
    rows = c.fetchall()
    print(f"=== Query: {q} (Found {len(rows)}) ===")
    for osm_id, pj, gj in rows:
        p = json.loads(pj)
        g = json.loads(gj)
        first_coord = g.get('coordinates', [[[]]])[0][0] if g.get('coordinates') else None
        print(f"  OSM {osm_id}: Name='{p.get('name')}', Street='{p.get('addr:street')}', Type='{p.get('building')}', Coords={first_coord}")

conn.close()
