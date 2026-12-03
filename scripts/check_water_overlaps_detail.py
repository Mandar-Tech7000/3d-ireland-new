import json
from shapely.geometry import shape

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bldg_data = json.load(f)

with open('data/raw/dublin_water.geojson', 'r', encoding='utf-8') as f:
    water_data = json.load(f)

water_shapes = [shape(f['geometry']) for f in water_data['features'] if f.get('geometry')]

major_overlaps = []

for feat in bldg_data['features']:
    p = feat.get('properties', {})
    geom = feat.get('geometry', {})
    try:
        b_shape = shape(geom)
        for w_shape in water_shapes:
            if b_shape.intersects(w_shape):
                inter = b_shape.intersection(w_shape)
                # Overlap in degrees squared: 1e-6 is ~10,000 sqm, 1e-7 is ~1,000 sqm, 1e-8 is ~100 sqm
                if inter.area > 1e-8:
                    major_overlaps.append({
                        "id": p.get('spatial_id') or p.get('osm_id'),
                        "name": p.get('name') or p.get('building_name'),
                        "area_sq_deg": inter.area,
                        "b_area": b_shape.area,
                        "pct_in_water": (inter.area / b_shape.area) * 100
                    })
    except Exception:
        pass

major_overlaps.sort(key=lambda x: x['area_sq_deg'], reverse=True)
print(f"Total buildings with >100 sqm in water: {len(major_overlaps)}")
for mo in major_overlaps[:25]:
    print(f"  {mo['id']}: {mo['name']} -> {mo['area_sq_deg']:.8f} deg2 ({mo['pct_in_water']:.1f}% in water)")

