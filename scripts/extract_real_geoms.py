import json

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bld_data = json.load(f)

# Build spatial lookup from dublin_buildings.geojson
real_polygons_by_id = {}
real_polygons_by_name = {}

for feat in bld_data['features']:
    p = feat.get('properties', {})
    osm_id = p.get('osm_id')
    sp_id = p.get('spatial_id')
    name = (p.get('name') or p.get('building_name') or '').strip().lower()
    g = feat.get('geometry', {})
    if osm_id:
        real_polygons_by_id[str(osm_id)] = (p, g)
    if sp_id:
        real_polygons_by_id[str(sp_id)] = (p, g)
    if name:
        real_polygons_by_name[name] = (p, g)

print(f"Indexed {len(real_polygons_by_id)} IDs and {len(real_polygons_by_name)} names.")

# Check Four Courts
if '13871512' in real_polygons_by_id:
    p, g = real_polygons_by_id['13871512']
    print(f"Four Courts 13871512 geometry: {g.get('type')} with {len(g.get('coordinates', [[]])[0])} points")
    print("Coords sample:", g.get('coordinates', [[]])[0][:3])

