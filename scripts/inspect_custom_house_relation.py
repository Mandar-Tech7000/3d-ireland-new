import json

with open('data/raw/buildings/city_centre_raw.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for el in data.get('elements', []):
    if el.get('id') == 610966:
        print("Relation 610966 found")
        members = el.get('members', [])
        print("Members count:", len(members))
        for m in members:
            print("  Member:", m.get('type'), m.get('ref'), m.get('role'), "has geom:", 'geometry' in m)
            if 'geometry' in m:
                print("    pts:", len(m['geometry']), m['geometry'][:2])
