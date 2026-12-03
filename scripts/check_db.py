import sqlite3

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
for row in conn.execute("SELECT type, name, sql FROM sqlite_master"):
    print(row[0], row[1])
    if row[2]:
        print("  ", row[2])
