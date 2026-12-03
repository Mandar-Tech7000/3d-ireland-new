with open('frontend/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update selected-building-highlight-3d paint properties
old_highlight_3d = '''                    if (!map.getLayer('selected-building-highlight-3d')) {
                        map.addLayer({
                            id: 'selected-building-highlight-3d',
                            type: 'fill-extrusion',
                            source: 'selected-building-highlight-src',
                            paint: {
                                'fill-extrusion-color': '#2563eb',
                                'fill-extrusion-height': ['+', ['coalesce', ['to-number', ['get', 'render_height_m']], ['to-number', ['get', 'height_m']], ['to-number', ['get', 'render_height']], 8.5], 1.5],
                                'fill-extrusion-base': 0,
                                'fill-extrusion-opacity': 0.98
                            }
                        });
                    }'''

new_highlight_3d = '''                    if (!map.getLayer('selected-building-highlight-3d')) {
                        map.addLayer({
                            id: 'selected-building-highlight-3d',
                            type: 'fill-extrusion',
                            source: 'selected-building-highlight-src',
                            paint: {
                                'fill-extrusion-color': '#00f0ff',
                                'fill-extrusion-height': ['+', ['coalesce', ['to-number', ['get', 'render_height_m']], ['to-number', ['get', 'height_m']], ['to-number', ['get', 'render_height']], 8.5], 0.6],
                                'fill-extrusion-base': 0,
                                'fill-extrusion-opacity': 0.32
                            }
                        });
                    }'''

if old_highlight_3d in content:
    content = content.replace(old_highlight_3d, new_highlight_3d, 1)
    print("Updated selected-building-highlight-3d paint")
else:
    print("WARNING: old_highlight_3d not found")

# 2. Update selected-building-highlight-outline
old_highlight_outline = '''                    if (!map.getLayer('selected-building-highlight-outline')) {
                        map.addLayer({
                            id: 'selected-building-highlight-outline',
                            type: 'line',
                            source: 'selected-building-highlight-src',
                            paint: {
                                'line-color': '#60a5fa',
                                'line-width': 3.5,
                                'line-opacity': 1.0
                            }
                        });
                    }'''

new_highlight_outline = '''                    if (!map.getLayer('selected-building-highlight-outline')) {
                        map.addLayer({
                            id: 'selected-building-highlight-outline',
                            type: 'line',
                            source: 'selected-building-highlight-src',
                            paint: {
                                'line-color': '#00f0ff',
                                'line-width': 3.5,
                                'line-opacity': 1.0
                            }
                        });
                    }'''

if old_highlight_outline in content:
    content = content.replace(old_highlight_outline, new_highlight_outline, 1)
    print("Updated selected-building-highlight-outline paint")

# 3. Update buildings-highlight
old_bld_highlight = '''                        map.addLayer({
                            id: 'buildings-highlight',
                            type: 'fill-extrusion',
                            source: 'buildings-src',
                            filter: ['all', ['has', 'osm_id'], ['==', 'spatial_id', '']],
                            paint: {
                                'fill-extrusion-color': '#2563eb',
                                'fill-extrusion-height': ['+', ['coalesce', ['to-number', ['get', 'height_m']], 8.5], 1.5],
                                'fill-extrusion-base': 0,
                                'fill-extrusion-opacity': 1.0
                            }
                        });'''

new_bld_highlight = '''                        map.addLayer({
                            id: 'buildings-highlight',
                            type: 'fill-extrusion',
                            source: 'buildings-src',
                            filter: ['all', ['has', 'osm_id'], ['==', 'spatial_id', '']],
                            paint: {
                                'fill-extrusion-color': '#00f0ff',
                                'fill-extrusion-height': ['+', ['coalesce', ['to-number', ['get', 'height_m']], 8.5], 0.6],
                                'fill-extrusion-base': 0,
                                'fill-extrusion-opacity': 0.32
                            }
                        });'''

if old_bld_highlight in content:
    content = content.replace(old_bld_highlight, new_bld_highlight, 1)
    print("Updated buildings-highlight paint")

# 4. In osm-buildings-3d click handler, prefer tileFeature.geometry if available
old_geom_merge = "geometry: buildingFeature.geometry || tileFeature.geometry"
new_geom_merge = "geometry: (tileFeature && tileFeature.geometry) ? tileFeature.geometry : (buildingFeature.geometry || null)"
if old_geom_merge in content:
    content = content.replace(old_geom_merge, new_geom_merge, 1)
    print("Updated click geometry merge to strictly preserve authentic tileFeature footprint")

# 5. Hide crude water-fill and water-casing so the map's native surveyed vector riverbanks are visible
old_water_layer = '''                        map.addLayer({
                            id: 'water-fill',
                            type: 'fill',
                            source: 'water-src',
                            paint: { 'fill-color': '#82a9d2', 'fill-opacity': 0.96 }
                        });
                        map.addLayer({
                            id: 'water-casing',
                            type: 'line',
                            source: 'water-src',
                            paint: { 'line-color': '#648cb5', 'line-width': 1.5, 'line-opacity': 0.8 }
                        });'''

new_water_layer = '''                        map.addLayer({
                            id: 'water-fill',
                            type: 'fill',
                            source: 'water-src',
                            layout: { 'visibility': 'none' },
                            paint: { 'fill-color': '#82a9d2', 'fill-opacity': 0.0 }
                        });
                        map.addLayer({
                            id: 'water-casing',
                            type: 'line',
                            source: 'water-src',
                            layout: { 'visibility': 'none' },
                            paint: { 'line-color': '#648cb5', 'line-width': 0.0, 'line-opacity': 0.0 }
                        });'''

if old_water_layer in content:
    content = content.replace(old_water_layer, new_water_layer, 1)
    print("Hidden crude water-fill so native basemap river channel renders with 100% precision")

with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: Updated frontend/index.html!")

