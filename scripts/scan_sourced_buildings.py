import json

# Search in data/sourced/osm_buildings_dublin_region.geojson
target_names = [
    "custom house",
    "the custom house",
    "teach an chustaim",
    "four courts",
    "the four courts",
    "trinity college",
    "dublin castle",
    "general post office",
    "gpo",
    "leinster house",
    "christ church cathedral",
    "saint patrick's cathedral",
    "guinness storehouse",
    "salesforce tower",
    "convention centre",
    "bank of ireland"
]

print("Scanning osm_buildings_dublin_region.geojson...")
found_count = 0

with open("data/sourced/osm_buildings_dublin_region.geojson", "r", encoding="utf-8") as f:
    for line in f:
        # Check if line contains GeoJSON feature with any target name
        for tn in target_names:
            if f'"{tn}"' in line.lower() or f': "{tn}' in line.lower():
                try:
                    feat = json.loads(line.strip().rstrip(','))
                    p = feat.get('properties', {})
                    g = feat.get('geometry', {})
                    pts = len(g.get('coordinates', [[]])[0]) if g.get('type') == 'Polygon' else len(g.get('coordinates', []))
                    print(f"MATCH: {p.get('name')} | OSM ID: {p.get('osm_id') or feat.get('id')} | Geom: {g.get('type')} with {pts} pts")
                    found_count += 1
                except Exception:
                    pass

print(f"Total found: {found_count}")

