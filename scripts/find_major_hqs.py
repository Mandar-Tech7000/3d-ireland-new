import sqlite3
import json

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
c = conn.cursor()

searches = [
    ('Meta / Grand Canal', '%Grand Canal Square%'),
    ('Amazon / Burlington', '%Burlington%'),
    ('Microsoft', '%Microsoft%'),
    ('Apple / Guild', '%Guild%'),
    ('Salesforce / North Wall', '%North Wall Quay%'),
    ('Trinity College', '%Trinity%'),
    ('Dublin Castle', '%Dublin Castle%'),
    ('Guinness Storehouse', '%Guinness%'),
    ('Convention Centre', '%Spencer%'),
    ('Custom House', '%Custom House%'),
    ('Aviva Stadium', '%Lansdowne%'),
    ('Croke Park', '%Jones%')
]

for label, term in searches:
    c.execute("SELECT osm_id, properties_json FROM buildings WHERE properties_json LIKE ? LIMIT 3", (term,))
    rows = c.fetchall()
    print(f"=== {label} (Found {len(rows)}) ===")
    for r in rows:
        p = json.loads(r[1])
        print(f"  OSM {r[0]}: Name='{p.get('name')}', HouseName='{p.get('addr:housename')}', Street='{p.get('addr:street')}', Levels={p.get('building:levels')}")

conn.close()
