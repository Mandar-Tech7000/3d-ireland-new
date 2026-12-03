import urllib.request
import json

# Let's query overpass API or OpenStreetMap API for way/relation for The Custom House (relation 610966 or way)
# The Custom House on Custom House Quay, Dublin 1
url = "https://overpass-api.de/api/interpreter?data=%5Bout%3Ajson%5D%5Btimeout%3A25%5D%3Brelation%28610966%29%3Bout+geom%3B"
print("Querying Overpass for relation 610966 geom...")
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Dublin3DCadastre/2.0'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    print(f"Elements: {len(data.get('elements', []))}")
    for el in data.get('elements', []):
        print("Type:", el.get('type'), "ID:", el.get('id'))
        members = el.get('members', [])
        print("Members:", len(members))
        for m in members[:5]:
            print("  m:", m.get('role'), len(m.get('geometry', [])))
        with open('data/raw/custom_house_overpass.json', 'w', encoding='utf-8') as cf:
            json.dump(data, cf)
        print("Saved to data/raw/custom_house_overpass.json")
except Exception as ex:
    print(f"Error querying overpass: {ex}")

