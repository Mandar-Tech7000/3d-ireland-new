import urllib.request
import json

test_points = [
    ("Central Dublin / O'Connell", -6.2603, 53.3498),
    ("Grand Canal Dock / Google", -6.2377, 53.3399),
    ("Ballsbridge", -6.2238, 53.3248),
    ("Tallaght Centre", -6.3720, 53.2870),
    ("Blanchardstown", -6.3910, 53.3920),
    ("Dún Laoghaire", -6.1340, 53.2960),
    ("Swords", -6.2230, 53.4580),
    ("Sandyford", -6.2050, 53.2720),
    ("Phibsborough", -6.2750, 53.3600),
    ("Drumcondra", -6.2520, 53.3650)
]

for label, lon, lat in test_points:
    url = f"http://127.0.0.1:8000/api/osm/building-at-point?lon={lon}&lat={lat}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read())
            p = data.get("properties", {})
            print(f"[{label}]")
            print(f"  Name: {p.get('name')}")
            print(f"  Address: {p.get('address')}")
            print(f"  District: {p.get('district')}")
            print(f"  Council: {p.get('planning_authority')}")
            print(f"  Eircode: {p.get('eircode')}")
            print(f"  Folio: {p.get('cadastral_folio')}")
            print(f"  Floors: {p.get('floors')} | Height: {p.get('height_m')}m | Area: {p.get('footprint_area_sqm')}m²")
    except Exception as e:
        print(f"[{label}] ERROR: {e}")

