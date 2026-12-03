import re

with open("frontend/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update areaSqM in getOverviewData
old_area = """                const levels = Number(p.levels || p.floors || p['building:levels'] || Math.max(1, Math.round(height / 3.4)));
                const areaSqM = Number(p.footprint_area_sqm || p.area_sqm || p.estimated_footprint_area_sqm || 145);"""

new_area = """                const levels = Number(p.levels || p.floors || p['building:levels'] || Math.max(1, Math.round(height / 3.4)));
                let areaSqM = Number(p.footprint_area_sqm || p.area_sqm || p.estimated_footprint_area_sqm || 0);
                if (!areaSqM || areaSqM <= 10) {
                    if (feat.geometry && feat.geometry.type === 'Polygon' && feat.geometry.coordinates && feat.geometry.coordinates[0]) {
                        areaSqM = calculatePolygonAreaSqM(feat.geometry.coordinates[0]);
                    } else {
                        areaSqM = 145;
                    }
                }"""

# Normalize CRLF for matching
content = content.replace(old_area.replace('\n', '\r\n'), new_area.replace('\n', '\r\n'))
if new_area.replace('\n', '\r\n') not in content:
    content = content.replace(old_area, new_area)

# 2. Update window.highlightBuildingOnMap to isolate single building
old_highlight = """                    window.highlightBuildingOnMap = (feat) => {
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
                    };"""

new_highlight = """                    window.highlightBuildingOnMap = (feat, clickLngLat) => {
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

                        // High-precision single building polygon isolation
                        let geom = feat.geometry;
                        if (geom && geom.type === 'MultiPolygon') {
                            const pt = clickLngLat || (feat.properties && (feat.properties.centroid_lon ? [feat.properties.centroid_lon, feat.properties.centroid_lat] : null));
                            geom = isolateSingleBuildingPolygon(geom, pt);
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
                            geometry: geom,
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

                        // Clear buildings-highlight so whole MultiPolygon clusters are never highlighted
                        if (map.getLayer('buildings-highlight')) {
                            map.setFilter('buildings-highlight', ['==', 'spatial_id', '']);
                        }
                    };"""

content = content.replace(old_highlight.replace('\n', '\r\n'), new_highlight.replace('\n', '\r\n'))
if new_highlight.replace('\n', '\r\n') not in content:
    content = content.replace(old_highlight, new_highlight)

# 3. Update buildings-3d click handler
old_b3d = """                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return;
                            if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;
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
                        });"""

new_b3d = """                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return;
                            if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;
                            if (!e.features || !e.features.length) return;
                            window._lastBuildingClickTime = Date.now();
                            const feat = e.features[0];
                            const isolatedGeom = isolateSingleBuildingPolygon(feat.geometry, e.lngLat);
                            const isolatedFeat = {
                                ...feat,
                                geometry: isolatedGeom
                            };
                            if (window.highlightBuildingOnMap) {
                                window.highlightBuildingOnMap(isolatedFeat, e.lngLat);
                            }
                            if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                window.appBridge.selectBuildingOverview(isolatedFeat);
                            }
                        });"""

content = content.replace(old_b3d.replace('\n', '\r\n'), new_b3d.replace('\n', '\r\n'))
if new_b3d.replace('\n', '\r\n') not in content:
    content = content.replace(old_b3d, new_b3d)

# 4. Update osm-buildings-3d click handler
old_osm_click = """                    map.on('click', 'osm-buildings-3d', async (e) => {
                        if (window.isUndergroundModeActive) return;
                        if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;
                        if (!e.features || !e.features.length) return; // STRICT LOCK: No building selection in underground mode!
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
                                    geometry: (tileFeature && tileFeature.geometry) ? tileFeature.geometry : (buildingFeature.geometry || null)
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
                    });"""

new_osm_click = """                    map.on('click', 'osm-buildings-3d', async (e) => {
                        if (window.isUndergroundModeActive) return;
                        if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;
                        if (!e.features || !e.features.length) return; // STRICT LOCK: No building selection in underground mode!
                        if (map.queryRenderedFeatures(e.point, { layers: ['buildings-3d'] }).length) return;
                        window._lastBuildingClickTime = Date.now();
                        const tileFeature = e.features[0];
                        const properties = tileFeature.properties || {};
                        const osmId = Number(tileFeature.id ?? properties.osm_id);
                        const coordLng = Number(e.lngLat.lng.toFixed(6));
                        const coordLat = Number(e.lngLat.lat.toFixed(6));
                        const coordSpatialId = `osm-${coordLng}-${coordLat}`;
                        const renderH = Number(properties.render_height) || 8.5;

                        // Isolate single clicked building polygon ring if MultiPolygon
                        const isolatedGeom = isolateSingleBuildingPolygon(tileFeature.geometry, e.lngLat);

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
                            geometry: isolatedGeom
                        };

                        // 1. Instant Single Building Highlight & Overview Card
                        if (window.highlightBuildingOnMap) {
                            window.highlightBuildingOnMap(fallbackFeature, e.lngLat);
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
                                const rawGeom = isolatedGeom || buildingFeature.geometry || null;
                                const finalGeom = isolateSingleBuildingPolygon(rawGeom, e.lngLat);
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
                                    geometry: finalGeom
                                };
                                if (window.highlightBuildingOnMap) {
                                    window.highlightBuildingOnMap(merged, e.lngLat);
                                }
                                if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                    window.appBridge.selectBuildingOverview(merged);
                                }
                            }
                        } catch (error) {
                            console.warn(`Could not load OSM building data:`, error);
                        }
                    });"""

content = content.replace(old_osm_click.replace('\n', '\r\n'), new_osm_click.replace('\n', '\r\n'))
if new_osm_click.replace('\n', '\r\n') not in content:
    content = content.replace(old_osm_click, new_osm_click)

# 5. Clear building highlight on overview close button
old_close_btn = """                                                onClick={() => {
                                                    setSelectedOverviewBuilding(null);
                                                    if (window.mapInstance && window.mapInstance.getLayer('buildings-highlight')) {
                                                        window.mapInstance.setFilter('buildings-highlight', ['==', 'spatial_id', '']);
                                                    }
                                                }}"""

new_close_btn = """                                                onClick={() => {
                                                    setSelectedOverviewBuilding(null);
                                                    if (window.highlightBuildingOnMap) {
                                                        window.highlightBuildingOnMap(null);
                                                    }
                                                    if (window.mapInstance && window.mapInstance.getLayer('buildings-highlight')) {
                                                        window.mapInstance.setFilter('buildings-highlight', ['==', 'spatial_id', '']);
                                                    }
                                                }}"""

content = content.replace(old_close_btn.replace('\n', '\r\n'), new_close_btn.replace('\n', '\r\n'))
if new_close_btn.replace('\n', '\r\n') not in content:
    content = content.replace(old_close_btn, new_close_btn)

# 6. Update selectedUtility CAD Inspector UI (Header & Specs)
old_util_head = """                                            <div style={{ fontSize: 13.5, fontWeight: 700, color: '#ffffff', lineHeight: 1.25 }}>
                                                {selectedUtility.name || selectedUtility.label}
                                            </div>
                                            <div style={{ fontSize: 10.5, color: '#93c5fd', marginTop: 3 }}>
                                                🏛️ <b>Operator:</b> {selectedUtility.authority || 'Dublin Statutory Authority'}
                                            </div>"""

new_util_head = """                                            <div style={{ fontSize: 13.5, fontWeight: 700, color: '#ffffff', lineHeight: 1.25 }}>
                                                {selectedUtility.engineering_title || selectedUtility.utility_type || selectedUtility.name || selectedUtility.label}
                                            </div>
                                            <div style={{ fontSize: 11, color: '#38bdf8', marginTop: 4, display: 'flex', alignItems: 'center', gap: 4 }}>
                                                <span>📍</span> <span style={{ color: '#94a3b8' }}>Corridor:</span> <span style={{ fontWeight: 600, color: '#e2e8f0' }}>{selectedUtility.street_corridor || selectedUtility.street || 'Dublin Subsurface Utility Corridor'}</span>
                                            </div>
                                            <div style={{ fontSize: 10.5, color: '#93c5fd', marginTop: 3 }}>
                                                🏛️ <b>Operator:</b> {selectedUtility.authority || 'Dublin Statutory Authority'}
                                            </div>"""

content = content.replace(old_util_head.replace('\n', '\r\n'), new_util_head.replace('\n', '\r\n'))
if new_util_head.replace('\n', '\r\n') not in content:
    content = content.replace(old_util_head, new_util_head)

old_util_spec = """                                                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: 4 }}>
                                                    <span style={{ color: '#94a3b8' }}>Asset Classification:</span>
                                                    <span style={{ fontWeight: 600, color: '#f1f5f9', textAlign: 'right' }}>{selectedUtility.asset_type || selectedUtility.name}</span>
                                                </div>"""

new_util_spec = """                                                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: 4 }}>
                                                    <span style={{ color: '#94a3b8' }}>Asset Specification:</span>
                                                    <span style={{ fontWeight: 600, color: '#38bdf8', textAlign: 'right' }}>{selectedUtility.engineering_title || selectedUtility.name}</span>
                                                </div>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: 4 }}>
                                                    <span style={{ color: '#94a3b8' }}>Subterranean Corridor:</span>
                                                    <span style={{ fontWeight: 600, color: '#f1f5f9', textAlign: 'right' }}>{selectedUtility.street_corridor || selectedUtility.street || 'Dublin City Centre Corridor'}</span>
                                                </div>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: 4 }}>
                                                    <span style={{ color: '#94a3b8' }}>Asset Classification:</span>
                                                    <span style={{ fontWeight: 600, color: '#f1f5f9', textAlign: 'right' }}>{selectedUtility.asset_type || selectedUtility.utility_type || selectedUtility.category}</span>
                                                </div>"""

content = content.replace(old_util_spec.replace('\n', '\r\n'), new_util_spec.replace('\n', '\r\n'))
if new_util_spec.replace('\n', '\r\n') not in content:
    content = content.replace(old_util_spec, new_util_spec)

# 7. Update hoveredUtility tooltip
old_hover_name = """                                    <div style={{ fontWeight: 700, fontSize: 11.5, color: '#ffffff', lineHeight: 1.3, marginBottom: 4 }}>
                                        {hoveredUtility.name}
                                    </div>"""

new_hover_name = """                                    <div style={{ fontWeight: 700, fontSize: 11.5, color: '#ffffff', lineHeight: 1.3, marginBottom: 4 }}>
                                        {hoveredUtility.engineering_title || hoveredUtility.utility_type || hoveredUtility.name}
                                    </div>
                                    {hoveredUtility.street_corridor && (
                                        <div style={{ fontSize: 10, color: '#93c5fd', marginTop: -2, marginBottom: 4 }}>
                                            📍 {hoveredUtility.street_corridor}
                                        </div>
                                    )}"""

content = content.replace(old_hover_name.replace('\n', '\r\n'), new_hover_name.replace('\n', '\r\n'))
if new_hover_name.replace('\n', '\r\n') not in content:
    content = content.replace(old_hover_name, new_hover_name)

# 8. Add Keyboard Flight Controller effect inside App component
flight_controller_code = """
            // 3D Keyboard Flight Controller (WASD, R, F, Q, E, T, G, Shift)
            useEffect(() => {
                const activeNavKeys = new Set();
                let animFrameId = null;

                const isTyping = () => {
                    const el = document.activeElement;
                    if (!el) return false;
                    const tag = el.tagName ? el.tagName.toLowerCase() : '';
                    return tag === 'input' || tag === 'textarea' || tag === 'select' || el.isContentEditable;
                };

                const onKeyDown = (e) => {
                    if (isTyping()) return;
                    const key = e.key.toLowerCase();
                    const navKeys = ['w', 'a', 's', 'd', 'r', 'f', 'q', 'e', 't', 'g', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift'];
                    if (navKeys.includes(key)) {
                        activeNavKeys.add(key);
                        if (['w', 'a', 's', 'd', 'r', 'f', 't', 'g', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(key)) {
                            e.preventDefault();
                        }
                    }
                };

                const onKeyUp = (e) => {
                    const key = e.key.toLowerCase();
                    activeNavKeys.delete(key);
                };

                const onBlur = () => {
                    activeNavKeys.clear();
                };

                window.addEventListener('keydown', onKeyDown, { passive: false });
                window.addEventListener('keyup', onKeyUp);
                window.addEventListener('blur', onBlur);

                const flightLoop = () => {
                    const map = window.mapInstance;
                    if (map && activeNavKeys.size > 0 && !isTyping()) {
                        const turbo = activeNavKeys.has('shift');
                        const panSpeed = turbo ? 18 : 7;
                        const zoomSpeed = turbo ? 0.05 : 0.02;
                        const bearingSpeed = turbo ? 1.5 : 0.7;
                        const pitchSpeed = turbo ? 1.2 : 0.6;

                        let dx = 0;
                        let dy = 0;

                        if (activeNavKeys.has('w') || activeNavKeys.has('arrowup')) dy -= panSpeed;
                        if (activeNavKeys.has('s') || activeNavKeys.has('arrowdown')) dy += panSpeed;
                        if (activeNavKeys.has('a') || activeNavKeys.has('arrowleft')) dx -= panSpeed;
                        if (activeNavKeys.has('d') || activeNavKeys.has('arrowright')) dx += panSpeed;

                        if (dx !== 0 || dy !== 0) {
                            map.panBy([dx, dy], { duration: 0 });
                        }

                        // R = Ascend / Fly In / Zoom In
                        if (activeNavKeys.has('r')) {
                            const curZoom = map.getZoom();
                            map.setZoom(Math.min(map.getMaxZoom() || 22, curZoom + zoomSpeed));
                        }
                        // F = Descend / Fly Out / Zoom Out
                        if (activeNavKeys.has('f')) {
                            const curZoom = map.getZoom();
                            map.setZoom(Math.max(map.getMinZoom() || 11, curZoom - zoomSpeed));
                        }

                        // Q / E = Rotate Yaw (Bearing)
                        if (activeNavKeys.has('q')) {
                            map.setBearing(map.getBearing() - bearingSpeed);
                        }
                        if (activeNavKeys.has('e')) {
                            map.setBearing(map.getBearing() + bearingSpeed);
                        }

                        // T / G = Pitch Tilt
                        if (activeNavKeys.has('t')) {
                            map.setPitch(Math.min(map.getMaxPitch() || 85, map.getPitch() + pitchSpeed));
                        }
                        if (activeNavKeys.has('g')) {
                            map.setPitch(Math.max(0, map.getPitch() - pitchSpeed));
                        }
                    }
                    animFrameId = requestAnimationFrame(flightLoop);
                };

                animFrameId = requestAnimationFrame(flightLoop);

                return () => {
                    window.removeEventListener('keydown', onKeyDown);
                    window.removeEventListener('keyup', onKeyUp);
                    window.removeEventListener('blur', onBlur);
                    if (animFrameId) cancelAnimationFrame(animFrameId);
                };
            }, []);
"""

hook_target = """            useEffect(() => {
                if (!twinRef.current) {
                    twinRef.current = new ArchitecturalDigitalTwinRenderer('twin-canvas-container');
                }
            }, []);"""

content = content.replace(hook_target.replace('\n', '\r\n'), (hook_target + "\n" + flight_controller_code).replace('\n', '\r\n'))
if flight_controller_code.replace('\n', '\r\n') not in content:
    content = content.replace(hook_target, hook_target + "\n" + flight_controller_code)

# 9. Add on-screen Flight Controls HUD badge in JSX
hud_badge_code = """
                            {/* 3D Keyboard Flight Controls HUD Badge */}
                            {!selectedTwinBuilding && (
                                <div style={{
                                    position: 'absolute', bottom: 18, left: 16, zIndex: 60, pointerEvents: 'auto',
                                    background: 'rgba(15, 23, 42, 0.92)', border: '1px solid rgba(56, 189, 248, 0.35)',
                                    borderRadius: 8, padding: '7px 11px', backdropFilter: 'blur(12px)',
                                    boxShadow: '0 8px 24px rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', gap: 9,
                                    color: '#f8fafc', fontSize: 10.5, fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif"
                                }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                                        <span style={{ fontSize: 13 }}>✈️</span>
                                        <span style={{ fontWeight: 800, color: '#38bdf8', letterSpacing: '0.4px', textTransform: 'uppercase', fontSize: 9.5 }}>3D Flight</span>
                                    </div>
                                    <div style={{ width: 1, height: 14, background: 'rgba(255,255,255,0.15)' }} />
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                                        <span style={{ display: 'inline-flex', gap: 2 }}>
                                            {['W', 'A', 'S', 'D'].map(k => (
                                                <kbd key={k} style={{ background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', borderRadius: 3, padding: '1px 4px', fontSize: 9, fontWeight: 700, color: '#e2e8f0', minWidth: 12, textAlign: 'center' }}>{k}</kbd>
                                            ))}
                                        </span>
                                        <span style={{ color: '#94a3b8' }}>Pan</span>
                                    </div>
                                    <div style={{ width: 1, height: 14, background: 'rgba(255,255,255,0.15)' }} />
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                                        <kbd style={{ background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', borderRadius: 3, padding: '1px 5px', fontSize: 9, fontWeight: 700, color: '#38bdf8' }}>R</kbd>
                                        <span style={{ color: '#94a3b8' }}>Ascend</span>
                                        <kbd style={{ background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', borderRadius: 3, padding: '1px 5px', fontSize: 9, fontWeight: 700, color: '#38bdf8' }}>F</kbd>
                                        <span style={{ color: '#94a3b8' }}>Descend</span>
                                    </div>
                                    <div style={{ width: 1, height: 14, background: 'rgba(255,255,255,0.15)' }} />
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                                        <kbd style={{ background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', borderRadius: 3, padding: '1px 5px', fontSize: 9, fontWeight: 700, color: '#a78bfa' }}>Q</kbd>
                                        <kbd style={{ background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)', borderRadius: 3, padding: '1px 5px', fontSize: 9, fontWeight: 700, color: '#a78bfa' }}>E</kbd>
                                        <span style={{ color: '#94a3b8' }}>Rotate</span>
                                    </div>
                                    <div style={{ width: 1, height: 14, background: 'rgba(255,255,255,0.15)' }} />
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                                        <kbd style={{ background: 'rgba(56,189,248,0.2)', border: '1px solid rgba(56,189,248,0.4)', borderRadius: 3, padding: '1px 5px', fontSize: 9, fontWeight: 700, color: '#38bdf8' }}>Shift</kbd>
                                        <span style={{ color: '#94a3b8' }}>Turbo</span>
                                    </div>
                                </div>
                            )}
"""

hud_target = "{/* Floating Dublin Subterranean Network Category HUD */}"
content = content.replace(hud_target, hud_badge_code + "\n                            " + hud_target)

with open("frontend/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully applied all frontend improvements!")
