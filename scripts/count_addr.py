import sqlite3

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
c = conn.cursor()
c.execute("SELECT COUNT(*) FROM buildings WHERE properties_json LIKE '%addr:street%'")
print('Buildings with addr:street:', c.fetchone()[0])
c.execute("SELECT COUNT(*) FROM buildings WHERE properties_json LIKE '%name%'")
print('Buildings with name:', c.fetchone()[0])
