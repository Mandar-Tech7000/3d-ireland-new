import sqlite3
import json
import re

conn = sqlite3.connect('data/processed/osm_buildings.sqlite')
c = conn.cursor()

def search_buildings(query, limit=10):
    q = query.strip().lower()
    terms = q.split()
    
    # 1. Search in sqlite properties_json
    # Use LIKE query for terms
    like_clause = " AND ".join(["properties_json LIKE ?" for _ in terms])
    params = [f"%{t}%" for t in terms]
    
    c.execute(f"SELECT osm_id, properties_json, geometry_json FROM buildings WHERE {like_clause} LIMIT {limit}", params)
    rows = c.fetchall()
    results = []
    for osm_id, pj, gj in rows:
        p = json.loads(pj)
        results.append({
            "osm_id": osm_id,
            "name": p.get("name"),
            "street": p.get("addr:street"),
            "building": p.get("building")
        })
    return results

print("Query 'google':", search_buildings("google", 5))
print("Query 'barrow':", search_buildings("barrow", 5))
print("Query 'burlington':", search_buildings("burlington", 5))

conn.close()
