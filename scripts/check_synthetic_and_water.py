import json
from shapely.geometry import shape

with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bldg_data = json.load(f)

with open('data/raw/dublin_water.geojson', 'r', encoding='utf-8') as f:
    water_data = json.load(f)

water_shapes = [shape(f['geometry']) for f in water_data['features'] if f.get('geometry')]

overlap_buildings = []
synthetic_boxes = []

for feat in bldg_data['features']:
    p = feat.get('properties', {})
    geom = feat.get('geometry', {})
    coords = geom.get('coordinates', [[]])[0] if geom.get('type') == 'Polygon' else []
    
    # Check if rectangular 5-point box
    if len(coords) == 5:
        xs = [c[0] for c in coords[:4]]
        ys = [c[1] for c in coords[:4]]
        if len(set(xs)) == 2 and len(set(ys)) == 2:
            synthetic_boxes.append((p.get('spatial_id') or p.get('osm_id'), p.get('name') or p.get('building_name'), [min(xs), min(ys), max(xs), max(ys)]))

    # Check water overlap
    try:
        b_shape = shape(geom)
        for w_idx, w_shape in enumerate(water_shapes):
            if b_shape.intersects(w_shape):
                overlap_area = b_shape.intersection(w_shape).area
                if overlap_area > 1e-8:
                    overlap_buildings.append((p.get('spatial_id') or p.get('osm_id'), p.get('name') or p.get('building_name'), overlap_area))
                    break
    except Exception as ex:
        pass

print(f"Total synthetic rectangular boxes: {len(synthetic_boxes)}")
for sb in synthetic_boxes[:20]:
    print("  Synthetic box:", sb)

print(f"\nTotal buildings overlapping water: {len(overlap_buildings)}")
for ob in overlap_buildings[:20]:
    print("  Water overlap:", ob)

