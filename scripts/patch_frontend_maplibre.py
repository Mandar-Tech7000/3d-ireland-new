with open("frontend/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update appBridge.selectBuildingOverview to strictly ignore clicks in underground mode
old_bridge_select = """                window.appBridge.selectBuildingOverview = (feat) => {
                    setSelectedOverviewBuilding(feat);
                    setSelectedUtility(null);
                    setHoveredUtility(null);
                    setHoverPoint(null);
                    setSelectedMapBuilding(null);
                };"""

new_bridge_select = """                window.appBridge.selectBuildingOverview = (feat) => {
                    if (window.isUndergroundModeActive) return; // Strict lock: Never select buildings in underground mode!
                    setSelectedOverviewBuilding(feat);
                    setSelectedUtility(null);
                    setHoveredUtility(null);
                    setHoverPoint(null);
                    setSelectedMapBuilding(null);
                };"""

if old_bridge_select in content:
    content = content.replace(old_bridge_select, new_bridge_select)

# 2. Update handleToggleUnderground to clear highlights and overview
old_toggle = """            const handleToggleUnderground = () => {
                const nextMode = !undergroundMode;
                setUndergroundMode(nextMode);
                window.isUndergroundModeActive = nextMode; // Global lock to disable building clicks!
                setSelectedOverviewBuilding(null); // Close any building overview card
                setHoveredUtility(null);
                setHoverPoint(null);"""

new_toggle = """            const handleToggleUnderground = () => {
                const nextMode = !undergroundMode;
                setUndergroundMode(nextMode);
                window.isUndergroundModeActive = nextMode; // Global lock to disable building clicks!
                setSelectedOverviewBuilding(null); // Close any building overview card
                if (window.highlightBuildingOnMap) window.highlightBuildingOnMap(null);
                setHoveredUtility(null);
                setHoverPoint(null);"""

if old_toggle in content:
    content = content.replace(old_toggle, new_toggle)

# 3. Update handleUtilityClick to explicitly clear any building highlight or overview
old_util_click = """                        const handleUtilityClick = (e) => {
                            if (!e.features || !e.features.length) return;
                            const feat = e.features[0];
                            const p = feat.properties;

                            if (e.originalEvent) {
                                e.originalEvent.stopPropagation();
                            }"""

new_util_click = """                        const handleUtilityClick = (e) => {
                            if (!e.features || !e.features.length) return;
                            const feat = e.features[0];
                            const p = feat.properties;

                            if (e.originalEvent) {
                                e.originalEvent.stopPropagation();
                            }

                            // Strictly dismiss any building selection & highlight when utility is clicked
                            if (window.highlightBuildingOnMap) {
                                window.highlightBuildingOnMap(null);
                            }
                            if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                setSelectedOverviewBuilding(null);
                            }"""

if old_util_click in content:
    content = content.replace(old_util_click, new_util_click)

# 4. Locate and replace building layers & click handlers
start_marker = "map.addLayer({\n                        id: 'osm-buildings-3d',"
end_marker = "// 5. Subterranean Utilities & Infrastructure"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

print(f"Indices: start={start_idx}, end={end_idx}")

if start_idx != -1 and end_idx != -1:
    replacement_layers_code = """map.addLayer({
                        id: 'osm-buildings-3d',
                        type: 'fill-extrusion',
                        source: 'openfreemap-tiles',
                        'source-layer': 'building',
                        minzoom: 10,
                        layout: { visibility: sourceLayerVisibilityRef.current.osmBuildings ? 'visible' : 'none' },
                        filter: ['!=', ['get', 'hide_3d'], true],
                        paint: {
                            'fill-extrusion-color': [
                                'interpolate', ['linear'],
                                ['case',
                                    ['>', ['to-number', ['get', 'render_height'], 0], 0],
                                    ['to-number', ['get', 'render_height'], 8.5],
                                    8.5
                                ],
                                0, '#384656',
                                12, '#2d3748',
                                25, '#1e293b',
                                50, '#0f172a'
                            ],
                            'fill-extrusion-height': [
                                'case',
                                ['>', ['to-number', ['get', 'render_height'], 0], 0],
                                ['to-number', ['get', 'render_height'], 8.5],
                                8.5
                            ],
                            'fill-extrusion-base': ['to-number', ['get', 'render_min_height'], 0],
                            'fill-extrusion-opacity': 0.94
                        }
                    });
                    map.addLayer({
                        id: 'osm-buildings-outline',
                        type: 'line',
                        source: 'openfreemap-tiles',
                        'source-layer': 'building',
                        minzoom: 11,
                        filter: ['!=', ['get', 'hide_3d'], true],
                        layout: { visibility: sourceLayerVisibilityRef.current.osmBuildings ? 'visible' : 'none' },
                        paint: {
                            'line-color': '#0f172a',
                            'line-width': ['interpolate', ['linear'], ['zoom'], 12, 0.35, 16, 0.85],
                            'line-opacity': 0.75
                        }
                    });

                    // Local detail records are rendered only when backed by an OSM ID.
                    if (bldGeo) {
                        map.addSource('buildings-src', { type: 'geojson', data: bldGeo });

                        // Ground cadastre boundary lines
                        map.addLayer({
                            id: 'buildings-footprint-lines',
                            type: 'line',
                            source: 'buildings-src',
                            filter: ['has', 'osm_id'],
                            paint: {
                                'line-color': '#5a6878',
                                'line-width': 1.0,
                                'line-opacity': 0.6
                            }
                        });

                        // 3D Building Extrusion (Uniform Architectural Dark Slate)
                        map.addLayer({
                            id: 'buildings-3d',
                            type: 'fill-extrusion',
                            source: 'buildings-src',
                            filter: ['has', 'osm_id'],
                            paint: {
                                'fill-extrusion-color': [
                                    'interpolate', ['linear'], ['coalesce', ['to-number', ['get', 'height_m']], 10.0],
                                    0, '#384656',
                                    12, '#2d3748',
                                    25, '#1e293b',
                                    50, '#0f172a'
                                ],
                                'fill-extrusion-height': ['coalesce', ['to-number', ['get', 'height_m']], 8.5],
                                'fill-extrusion-base': 0,
                                'fill-extrusion-opacity': 0.94
                            }
                        });

                        // Active Building Highlight
                        map.addLayer({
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
                        });

                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return; // STRICT LOCK: No building selection in underground mode!
                            if (!e.features || !e.features.length) return;
                            window._lastBuildingClickTime = Date.now();
                            const feat = e.features[0];
                            const spId = feat.properties.spatial_id || feat.properties.building_id;
                            if (map.getLayer('buildings-highlight')) {
                                map.setFilter('buildings-highlight', ['==', 'spatial_id', spId]);
                            }
                            if (window.highlightBuildingOnMap) {
                                window.highlightBuildingOnMap(feat);
                            }
                            if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                window.appBridge.selectBuildingOverview(feat);
                            }
                        });

                        map.on('mouseenter', 'buildings-3d', () => {
                            if (!window.isUndergroundModeActive) map.getCanvas().style.cursor = 'pointer';
                        });
                        map.on('mouseleave', 'buildings-3d', () => {
                            map.getCanvas().style.cursor = '';
                        });
                    }

                    // Universal Active Building Highlight Source & Layers
                    if (!map.getSource('selected-building-highlight-src')) {
                        map.addSource('selected-building-highlight-src', {
                            type: 'geojson',
                            data: { type: 'FeatureCollection', features: [] }
                        });
                    }
                    if (!map.getLayer('selected-building-highlight-3d')) {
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
                    }
                    if (!map.getLayer('selected-building-highlight-outline')) {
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
                    }

                    window.highlightBuildingOnMap = (feat) => {
                        if (!map) return;
                        const highlightSrc = map.getSource('selected-building-highlight-src');
                        if (!highlightSrc) return;

                        if (!feat || !feat.geometry || window.isUndergroundModeActive) {
                            highlightSrc.setData({ type: 'FeatureCollection', features: [] });
                            if (map.getLayer('buildings-highlight')) {
                                map.setFilter('buildings-highlight', ['==', 'spatial_id', '']);
                            }
                            return;
                        }

                        const props = feat.properties || {};
                        const height = Number(
                            props.render_height_m ??
                            props.height_m ??
                            props.render_height ??
                            (props.levels ? Number(props.levels) * 3.4 : (props['building:levels'] ? Number(props['building:levels']) * 3.4 : 8.5))
                        ) || 8.5;

                        const highlightFeat = {
                            type: 'Feature',
                            geometry: feat.geometry,
                            properties: {
                                ...props,
                                render_height_m: height,
                                height_m: height,
                                render_height: height,
                                highlight_color: '#2563eb'
                            }
                        };

                        highlightSrc.setData({
                            type: 'FeatureCollection',
                            features: [highlightFeat]
                        });

                        const spId = props.spatial_id || props.building_id;
                        if (map.getLayer('buildings-highlight')) {
                            map.setFilter('buildings-highlight', spId ? ['==', 'spatial_id', spId] : ['==', 'spatial_id', '']);
                        }
                    };

                    map.on('click', 'osm-buildings-3d', async (e) => {
                        if (window.isUndergroundModeActive || !e.features || !e.features.length) return; // STRICT LOCK: No building selection in underground mode!
                        if (map.queryRenderedFeatures(e.point, { layers: ['buildings-3d'] }).length) return;
                        window._lastBuildingClickTime = Date.now();
                        const tileFeature = e.features[0];
                        const properties = tileFeature.properties || {};
                        const osmId = Number(tileFeature.id ?? properties.osm_id);
                        const coordLng = Number(e.lngLat.lng.toFixed(6));
                        const coordLat = Number(e.lngLat.lat.toFixed(6));
                        const coordSpatialId = `osm-${coordLng}-${coordLat}`;
                        const renderH = Number(properties.render_height) || 8.5;

                        const fallbackFeature = {
                            ...tileFeature,
                            properties: {
                                ...properties,
                                osm_id: Number.isSafeInteger(osmId) && osmId > 0 ? osmId : null,
                                spatial_id: Number.isSafeInteger(osmId) && osmId > 0 ? String(osmId) : coordSpatialId,
                                render_height_m: renderH,
                                height_m: renderH,
                                centroid_lon: coordLng,
                                centroid_lat: coordLat
                            },
                            geometry: tileFeature.geometry
                        };

                        // 1. Instant Royal Blue Highlight & Overview Card
                        if (window.highlightBuildingOnMap) {
                            window.highlightBuildingOnMap(fallbackFeature);
                        }
                        if (window.appBridge && window.appBridge.selectBuildingOverview) {
                            window.appBridge.selectBuildingOverview(fallbackFeature);
                        }

                        // 2. Query authoritative spatial building database
                        try {
                            let response = null;
                            if (Number.isSafeInteger(osmId) && osmId > 0) {
                                try {
                                    response = await fetch(`/api/osm/building/${osmId}`);
                                    if (!response.ok) response = null;
                                } catch (err) {
                                    response = null;
                                }
                            }
                            if (!response) {
                                try {
                                    response = await fetch(`/api/osm/building-at-point?lon=${coordLng}&lat=${coordLat}`);
                                    if (!response.ok) response = null;
                                } catch (err) {
                                    response = null;
                                }
                            }
                            if (window.isUndergroundModeActive) return;
                            if (response) {
                                const buildingFeature = await response.json();
                                if (window.isUndergroundModeActive) return;
                                const bProps = buildingFeature.properties || {};
                                const merged = {
                                    ...buildingFeature,
                                    properties: {
                                        ...properties,
                                        ...bProps,
                                        osm_id: bProps.osm_id || (Number.isSafeInteger(osmId) && osmId > 0 ? osmId : null),
                                        spatial_id: bProps.spatial_id || (Number.isSafeInteger(osmId) && osmId > 0 ? String(osmId) : coordSpatialId),
                                        render_height_m: bProps.render_height_m || renderH,
                                        height_m: bProps.height_m || renderH
                                    },
                                    geometry: buildingFeature.geometry || tileFeature.geometry
                                };
                                if (window.highlightBuildingOnMap) {
                                    window.highlightBuildingOnMap(merged);
                                }
                                if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                    window.appBridge.selectBuildingOverview(merged);
                                }
                            }
                        } catch (error) {
                            console.warn(`Could not load OSM building data:`, error);
                        }
                    });
                    map.on('mouseenter', 'osm-buildings-3d', () => {
                        if (!window.isUndergroundModeActive) map.getCanvas().style.cursor = 'pointer';
                    });
                    map.on('mouseleave', 'osm-buildings-3d', () => {
                        map.getCanvas().style.cursor = '';
                    });

                    """
    content = content[:start_idx] + replacement_layers_code + content[end_idx:]
    with open("frontend/index.html", "w", encoding="utf-8") as f:
        f.write(content)
    print("MapLibre building layers & click handlers successfully patched!")
else:
    print("Could not find start/end markers.")
