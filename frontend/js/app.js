// Dublin 3D Cadastre - MapLibre GL 3D Engine & Camera Controller

let map;
let isOrbiting = false;
let orbitReqId = null;

const DUBLIN_CENTER = [-6.2385, 53.3468];

const MAP_STYLE = {
    version: 8,
    sources: {
        'carto-dark': {
            type: 'raster',
            tiles: [
                'https://a.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}@2x.png',
                'https://b.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}@2x.png',
                'https://c.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}@2x.png'
            ],
            tileSize: 256,
            attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
        }
    },
    layers: [
        {
            id: 'carto-dark-layer',
            type: 'raster',
            source: 'carto-dark',
            minzoom: 0,
            maxzoom: 20
        }
    ]
};

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    initControls();
    loadAnalyticsHUD();
});

function initMap() {
    map = new maplibregl.Map({
        container: 'map',
        style: MAP_STYLE,
        center: DUBLIN_CENTER,
        zoom: 15.5,
        pitch: 58,
        bearing: -22,
        maxPitch: 85,
        antialias: true
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');

    map.on('load', async () => {
        setup3DLighting();
        await loadCadastreLayers();
        setupInteractionEvents();
        teleportTo('capital-dock');
    });
}

function setup3DLighting() {
    map.setLight({
        anchor: 'map',
        color: '#ffffff',
        intensity: 0.75,
        position: [1.5, 215, 48]
    });
}

async function loadCadastreLayers() {
    try {
        const [waterRes, roadsRes, foliosRes, subRes, bldRes] = await Promise.all([
            fetch('/api/v1/cadastre/water'),
            fetch('/api/v1/cadastre/roads'),
            fetch('/api/v1/cadastre/folios'),
            fetch('/api/v1/cadastre/subsurface'),
            fetch('/api/v1/cadastre/buildings')
        ]);

        const waterData = await waterRes.json();
        const roadsData = await roadsRes.json();
        const foliosData = await foliosRes.json();
        const subData = await subRes.json();
        const bldData = await bldRes.json();

        map.addSource('dublin-water-src', { type: 'geojson', data: waterData });
        map.addLayer({
            id: 'dublin-water',
            type: 'fill',
            source: 'dublin-water-src',
            paint: {
                'fill-color': '#032b43',
                'fill-opacity': 0.88
            }
        });
        map.addLayer({
            id: 'dublin-water-edge',
            type: 'line',
            source: 'dublin-water-src',
            paint: {
                'line-color': '#38bdf8',
                'line-width': 1.5,
                'line-opacity': 0.6
            }
        });

        map.addSource('dublin-roads-src', { type: 'geojson', data: roadsData });
        map.addLayer({
            id: 'dublin-roads',
            type: 'line',
            source: 'dublin-roads-src',
            paint: {
                'line-color': [
                    'match', ['get', 'highway'],
                    'bridge_landmark', '#38bdf8',
                    'primary_bridge', '#0ea5e9',
                    'trunk', '#475569',
                    'primary', '#334155',
                    '#1e293b'
                ],
                'line-width': [
                    'match', ['get', 'highway'],
                    'bridge_landmark', 4.0,
                    'primary_bridge', 3.5,
                    'trunk', 3.0,
                    2.0
                ],
                'line-opacity': 0.85
            }
        });

        map.addSource('dublin-folios-src', { type: 'geojson', data: foliosData });
        map.addLayer({
            id: 'dublin-folios',
            type: 'line',
            source: 'dublin-folios-src',
            paint: {
                'line-color': '#f59e0b',
                'line-width': 1.2,
                'line-dasharray': [3, 2],
                'line-opacity': 0.7
            }
        });

        map.addSource('dublin-subsurface-src', { type: 'geojson', data: subData });
        map.addLayer({
            id: 'dublin-subsurface-glow',
            type: 'line',
            source: 'dublin-subsurface-src',
            filter: ['==', '$type', 'LineString'],
            paint: {
                'line-color': '#c084fc',
                'line-width': 7.0,
                'line-opacity': 0.35,
                'line-blur': 3.0
            }
        });
        map.addLayer({
            id: 'dublin-subsurface',
            type: 'line',
            source: 'dublin-subsurface-src',
            filter: ['==', '$type', 'LineString'],
            paint: {
                'line-color': '#a855f7',
                'line-width': 3.5,
                'line-dasharray': [2, 2]
            }
        });
        map.addLayer({
            id: 'dublin-subsurface-basements',
            type: 'fill',
            source: 'dublin-subsurface-src',
            filter: ['==', '$type', 'Polygon'],
            paint: {
                'fill-color': '#7e22ce',
                'fill-opacity': 0.35
            }
        });

        map.addSource('dublin-buildings-src', { type: 'geojson', data: bldData });
        map.addLayer({
            id: 'dublin-3d-buildings',
            type: 'fill-extrusion',
            source: 'dublin-buildings-src',
            paint: {
                'fill-extrusion-color': [
                    'interpolate', ['linear'], ['get', 'height_m'],
                    0, '#0284c7',
                    25, '#38bdf8',
                    45, '#f59e0b',
                    70, '#f43f5e'
                ],
                'fill-extrusion-height': ['get', 'height_m'],
                'fill-extrusion-base': 0,
                'fill-extrusion-opacity': 0.88
            }
        });

        if (bldData && bldData.features && bldData.features.length > 0) {
            renderPropertyInspector(bldData.features[0].properties);
        }

    } catch (e) {
        console.error("Error loading Dublin geospatial cadastre layers:", e);
    }
}

function setupInteractionEvents() {
    map.on('click', 'dublin-3d-buildings', (e) => {
        if (e.features && e.features.length > 0) {
            renderPropertyInspector(e.features[0].properties);
        }
    });

    map.on('mouseenter', 'dublin-3d-buildings', () => { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', 'dublin-3d-buildings', () => { map.getCanvas().style.cursor = ''; });

    map.on('click', 'dublin-subsurface', (e) => {
        if (e.features && e.features.length > 0) {
            const props = e.features[0].properties;
            const infoDiv = document.getElementById('property-info');
            infoDiv.innerHTML = `
                <div class="prop-card" style="border-color:#a855f7;">
                    <div class="prop-title">${props.name}</div>
                    <div class="prop-subtitle">${props.infrastructure_type} • Status: <strong style="color:#a855f7;">${props.status}</strong></div>
                    <div class="vpid-box" style="background:#2e1065; border-color:#a855f7;">
                        <span class="vpid-label">Subsurface Cadastral Stratum</span>
                        <span class="vpid-code">IE-DN-SUB-${props.id}-U-DEPTH</span>
                    </div>
                    <div class="prop-grid">
                        <div class="prop-stat">
                            <span class="stat-label">Depth Stratum</span>
                            <span class="stat-val" style="color:#c084fc; font-size:11px;">${props.depth_range}</span>
                        </div>
                        <div class="prop-stat">
                            <span class="stat-label">Bore Diameter</span>
                            <span class="stat-val" style="color:#c084fc;">${props.diameter_m || 10.0} m</span>
                        </div>
                    </div>
                </div>
            `;
        }
    });
}

function initControls() {
    const toggleLayer = (id, elemId) => {
        const el = document.getElementById(elemId);
        if (el) {
            el.addEventListener('change', (e) => {
                const vis = e.target.checked ? 'visible' : 'none';
                if (map.getLayer(id)) map.setLayoutProperty(id, 'visibility', vis);
                if (id === 'dublin-water' && map.getLayer('dublin-water-edge')) {
                    map.setLayoutProperty('dublin-water-edge', 'visibility', vis);
                }
                if (id === 'dublin-subsurface' && map.getLayer('dublin-subsurface-glow')) {
                    map.setLayoutProperty('dublin-subsurface-glow', 'visibility', vis);
                    map.setLayoutProperty('dublin-subsurface-basements', 'visibility', vis);
                }
            });
        }
    };

    toggleLayer('dublin-3d-buildings', 'layer-3d-buildings');
    toggleLayer('dublin-water', 'layer-water');
    toggleLayer('dublin-roads', 'layer-roads');
    toggleLayer('dublin-subsurface', 'layer-subsurface');
    toggleLayer('dublin-folios', 'layer-folios');

    const floorSlider = document.getElementById('floor-slider');
    if (floorSlider) {
        floorSlider.addEventListener('input', (e) => {
            const val = parseInt(e.target.value);
            const label = document.getElementById('floor-val');
            if (val >= 25) {
                label.innerText = 'All Floors (≤ 25)';
                map.setFilter('dublin-3d-buildings', null);
            } else {
                label.innerText = `≤ Level ${val}`;
                map.setFilter('dublin-3d-buildings', ['<=', ['get', 'levels'], val]);
            }
        });
    }

    const solarSlider = document.getElementById('solar-slider');
    if (solarSlider) {
        solarSlider.addEventListener('input', async (e) => {
            const hour = parseFloat(e.target.value);
            const hourInt = Math.floor(hour);
            const mins = (hour % 1 === 0.5) ? '30' : '00';
            document.getElementById('solar-val').innerText = `${String(hourInt).padStart(2, '0')}:${mins}`;

            try {
                const resp = await fetch(`/api/v1/solar/position?hour=${hour}`);
                const data = await resp.json();

                document.getElementById('sun-elev').innerText = `${data.solar_elevation_deg}°`;
                document.getElementById('sun-azimuth').innerText = `${data.solar_azimuth_deg}°`;
                document.getElementById('sun-shadow').innerText = `${data.shadow_length_multiplier}x`;

                map.setLight({
                    anchor: 'map',
                    color: '#ffffff',
                    intensity: data.sun_is_above_horizon ? 0.75 : 0.2,
                    position: [1.5, data.solar_azimuth_deg, Math.max(5, data.solar_elevation_deg)]
                });
            } catch (err) {
                console.error("Solar calculation error:", err);
            }
        });
    }
}

const LANDMARK_COORDS = {
    // Whole Dublin Macro Panorama
    'whole-dublin': { center: [-6.2550, 53.3450], pitch: 50, bearing: -25, zoom: 13.8 },
    'panorama': { center: [-6.2420, 53.3465], pitch: 58, bearing: -28, zoom: 15.0 },
    
    // Core Districts & Iconic Landmarks across Whole Dublin
    'city-centre': { center: [-6.2550, 53.3470], pitch: 58, bearing: -28, zoom: 15.2 },
    'docklands': { center: [-6.2336, 53.3458], pitch: 65, bearing: -40, zoom: 16.8 },
    'aviva-ballsbridge': { center: [-6.2285, 53.3352], pitch: 62, bearing: -35, zoom: 16.5 },
    'croke-park': { center: [-6.2515, 53.3608], pitch: 60, bearing: 25, zoom: 16.5 },
    'historic-west': { center: [-6.2710, 53.3435], pitch: 58, bearing: -15, zoom: 16.2 },
    'phoenix-park': { center: [-6.3150, 53.3530], pitch: 52, bearing: 45, zoom: 14.8 },
    'poolbeg-port': { center: [-6.1920, 53.3420], pitch: 65, bearing: -70, zoom: 15.5 },
    'georgian-south': { center: [-6.2550, 53.3410], pitch: 58, bearing: -20, zoom: 16.2 },
    'kilmainham-guinness': { center: [-6.2920, 53.3430], pitch: 58, bearing: 30, zoom: 16.2 },
    
    // Individual Architectural Landmarks
    'capital-dock': { center: [-6.2336, 53.3458], pitch: 65, bearing: -40, zoom: 16.8 },
    'exo-building': { center: [-6.2287, 53.3486], pitch: 62, bearing: 30, zoom: 16.8 },
    'ccd': { center: [-6.2394, 53.3484], pitch: 60, bearing: -10, zoom: 16.6 },
    'custom-house': { center: [-6.2498, 53.3486], pitch: 55, bearing: 15, zoom: 16.5 },
    'google-docks': { center: [-6.2388, 53.3402], pitch: 60, bearing: -60, zoom: 16.8 },
    'central-bank': { center: [-6.2363, 53.3479], pitch: 60, bearing: 25, zoom: 16.8 },
    'beckett-bridge': { center: [-6.2415, 53.3472], pitch: 65, bearing: -75, zoom: 17.0 },
    'port-tunnel': { center: [-6.2280, 53.3500], pitch: 68, bearing: 45, zoom: 16.0 }
};

function toggleSidebar(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.toggle('collapsed');
    const isLeft = (id === 'sidebar-left');
    const btn = document.getElementById(isLeft ? 'toggle-left-sidebar' : 'toggle-right-sidebar');
    if (btn) {
        if (isLeft) {
            btn.innerHTML = el.classList.contains('collapsed') ? '▶' : '◀';
        } else {
            btn.innerHTML = el.classList.contains('collapsed') ? '◀' : '▶';
        }
    }
}

function teleportTo(landmarkKey) {
    stopOrbit();
    const target = LANDMARK_COORDS[landmarkKey];
    if (target && map) {
        map.flyTo({
            center: target.center,
            pitch: target.pitch,
            bearing: target.bearing,
            zoom: target.zoom,
            speed: 1.2,
            curve: 1.4,
            essential: true
        });

        setTimeout(() => {
            const features = map.queryRenderedFeatures(map.project(target.center), { layers: ['dublin-3d-buildings'] });
            if (features && features.length > 0) {
                renderPropertyInspector(features[0].properties);
            }
        }, 800);
    }
}

function setCameraView(mode) {
    stopOrbit();
    if (!map) return;

    if (mode === 'docklands-flyover') {
        map.flyTo({
            center: [-6.2250, 53.3470],
            zoom: 15.6,
            pitch: 62,
            bearing: -85,
            duration: 8000,
            essential: true
        });
    } else if (mode === 'liffey-cruise') {
        map.flyTo({
            center: [-6.2450, 53.3475],
            zoom: 16.5,
            pitch: 75,
            bearing: -90,
            duration: 7000,
            essential: true
        });
    } else if (mode === 'overhead') {
        map.easeTo({ pitch: 0, bearing: 0, zoom: 15.2 });
    } else if (mode === 'isometric') {
        map.easeTo({ pitch: 60, bearing: -45, zoom: 15.6 });
    } else if (mode === 'street') {
        map.easeTo({ pitch: 80, bearing: -15, zoom: 17.4 });
    }
}

function toggle3DOrbit() {
    if (isOrbiting) {
        stopOrbit();
    } else {
        startOrbit();
    }
}

function startOrbit() {
    isOrbiting = true;
    const btn = document.getElementById('btn-orbit');
    if (btn) btn.innerText = '⏹️ Stop 3D Orbit';

    function orbitStep() {
        if (!isOrbiting || !map) return;
        map.setBearing(map.getBearing() + 0.25);
        orbitReqId = requestAnimationFrame(orbitStep);
    }
    orbitStep();
}

function stopOrbit() {
    isOrbiting = false;
    if (orbitReqId) {
        cancelAnimationFrame(orbitReqId);
        orbitReqId = null;
    }
    const btn = document.getElementById('btn-orbit');
    if (btn) btn.innerText = '🎥 Start 360° Cinematic Orbit';
}

function simulateKey(key, isDown) {
    if (!map) return;
    if (key === 'w') map.panBy([0, -40]);
    if (key === 's') map.panBy([0, 40]);
    if (key === 'a') map.panBy([-40, 0]);
    if (key === 'd') map.panBy([40, 0]);
    if (key === 'q') map.setBearing(map.getBearing() - 10);
    if (key === 'e') map.setBearing(map.getBearing() + 10);
    if (key === 'r') map.setPitch(Math.min(85, map.getPitch() + 5));
    if (key === 'f') map.setPitch(Math.max(0, map.getPitch() - 5));
}

async function loadAnalyticsHUD() {
    try {
        const resp = await fetch('/api/v1/analytics/summary');
        if (resp.ok) {
            const data = await resp.json();
            const m = data.metrics;
            document.getElementById('hud-total-units').innerText = `${m.total_registered_3d_units} Volumetric Units`;
            document.getElementById('hud-total-volume').innerText = `${m.aggregate_enclosed_volume_m3.toLocaleString()} m³`;
            document.getElementById('hud-total-area').innerText = `${m.aggregate_gross_floor_area_sqm.toLocaleString()} m²`;
        }
    } catch (e) {
        console.warn("Analytics HUD fetch skipped:", e);
    }
}
