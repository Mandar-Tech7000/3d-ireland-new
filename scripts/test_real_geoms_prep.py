import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bld_data = json.load(f)

lookup = {}
for feat in bld_data['features']:
    p = feat.get('properties', {})
    oid = str(p.get('osm_id'))
    lookup[oid] = feat

print(f"Indexed {len(lookup)} OSM IDs.")

def get_geom(oid):
    f = lookup.get(str(oid))
    if f:
        return f['geometry']
    return None

# Verify Four Courts
fc_geom = get_geom("13871512")
print("Four Courts geom:", fc_geom['type'], len(fc_geom['coordinates'][0]))
lons = [p[0] for p in fc_geom['coordinates'][0]]
lats = [p[1] for p in fc_geom['coordinates'][0]]
print(f"Four Courts: Lon [{min(lons):.6f}, {max(lons):.6f}], Lat [{min(lats):.6f}, {max(lats):.6f}]")

