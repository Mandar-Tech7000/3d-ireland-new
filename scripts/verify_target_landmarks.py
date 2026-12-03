import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bld_data = json.load(f)

lookup = {}
for feat in bld_data['features']:
    p = feat.get('properties', {})
    oid = str(p.get('osm_id'))
    lookup[oid] = feat

target_ids = {
    "13871512": "The Four Courts",
    "464438475": "Salesforce Tower",
    "60270053": "Convention Centre Dublin",
    "44597908": "Guinness Storehouse",
    "27291101": "Christ Church Cathedral",
    "43981182": "Saint Patrick's Cathedral",
    "23722561": "3Arena",
    "230613106": "The Mansion House",
    "405558913": "Apple One Dockland Central",
    "231082842": "Leinster House",
    "25631305": "Dublin Castle",
    "251580554": "Bank of Ireland College Green",
    "102694959": "Meta / Grand Canal Square",
    "176235361": "Stripe / Grand Canal Street Lower"
}

for oid, name in target_ids.items():
    if oid in lookup:
        f = lookup[oid]
        g = f['geometry']
        p = f['properties']
        pts = len(g.get('coordinates', [[]])[0]) if g.get('type') == 'Polygon' else len(g.get('coordinates', []))
        print(f"OK: {name} (ID {oid}) -> {g.get('type')} with {pts} pts, Area: {p.get('area_sqm') or p.get('footprint_area_sqm')} sqm")
    else:
        print(f"MISSING: {name} (ID {oid})")

