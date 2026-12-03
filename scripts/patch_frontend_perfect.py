import re
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
INDEX_PATH = BASE_DIR / "frontend" / "index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add searchDebounceRef to the top of Dublin3DCadastreApp
debounce_ref_code = '''            const searchDebounceRef = useRef(null);'''
if 'const searchDebounceRef' not in content:
    content = content.replace("const [searchQuery, setSearchQuery] = useState('');",
                              "const [searchQuery, setSearchQuery] = useState('');\n            const searchDebounceRef = useRef(null);")

# 2. Replace handleSearch with authoritative API debounced search
old_search_pattern = re.compile(r'const handleSearch = \(q\) => \{.*?setSearchResults\(matched\);\s*\};', re.DOTALL)

new_handle_search = '''const handleSearch = (q) => {
                setSearchQuery(q);
                if (!q || !q.trim()) {
                    setSearchResults([]);
                    return;
                }
                const term = q.trim();

                // 1. Instant local filter for instant feedback
                if (buildingsData && buildingsData.features) {
                    const lterm = term.toLowerCase();
                    const localMatches = (buildingsData.features || []).filter(f => {
                        const p = f.properties || {};
                        return (
                            (p.name && p.name.toLowerCase().includes(lterm)) ||
                            (p.street && p.street.toLowerCase().includes(lterm)) ||
                            (p.spatial_id && p.spatial_id.toLowerCase().includes(lterm)) ||
                            (p.building_id && p.building_id.toLowerCase().includes(lterm)) ||
                            (p.eircode && p.eircode.toLowerCase().includes(lterm))
                        );
                    }).slice(0, 4).map(f => ({
                        ...f,
                        badge: f.properties?.building ? f.properties.building.toUpperCase() : 'CADASTRE',
                        id: f.properties?.spatial_id || f.id
                    }));
                    if (localMatches.length > 0) {
                        setSearchResults(localMatches);
                    }
                }

                // 2. Authoritative backend search (/api/search)
                if (searchDebounceRef.current) {
                    clearTimeout(searchDebounceRef.current);
                }
                searchDebounceRef.current = setTimeout(async () => {
                    try {
                        const res = await fetch(`/api/search?q=${encodeURIComponent(term)}`);
                        if (res.ok) {
                            const data = await res.json();
                            if (data && data.results && data.results.length > 0) {
                                const apiResults = data.results.map(r => ({
                                    type: 'Feature',
                                    id: r.id,
                                    properties: { ...r },
                                    geometry: r.geometry || {
                                        type: 'Polygon',
                                        coordinates: [[
                                            [r.centroid_lon - 0.0003, r.centroid_lat - 0.0002],
                                            [r.centroid_lon + 0.0003, r.centroid_lat - 0.0002],
                                            [r.centroid_lon + 0.0003, r.centroid_lat + 0.0002],
                                            [r.centroid_lon - 0.0003, r.centroid_lat + 0.0002],
                                            [r.centroid_lon - 0.0003, r.centroid_lat - 0.0002]
                                        ]]
                                    }
                                }));
                                setSearchResults(apiResults);
                            }
                        }
                    } catch (err) {
                        console.error("Backend search error:", err);
                    }
                }, 100);
            };'''

if old_search_pattern.search(content):
    content = old_search_pattern.sub(lambda m: new_handle_search, content)
    print("Replaced handleSearch with backend API search!")
else:
    print("Could not match old_search_pattern!")

# 3. Clean up corrupted characters
content = content.replace('?? <b>Operator:</b>', '🏛️ <b>Operator:</b>')
content = content.replace('?? Base:', '🗺️ Base:')
content = content.replace('? CAD Engineering Specifications', '⚙️ CAD Engineering Specifications')

# 4. Update initial camera view to Grand Canal Dock 3D perspective
content = content.replace("center: [DUBLIN_CENTER.lon, DUBLIN_CENTER.lat],\n                    zoom: 13.8,\n                    pitch: 60,\n                    bearing: -22,",
                          "center: [-6.2410, 53.3440],\n                    zoom: 15.6,\n                    pitch: 62,\n                    bearing: -22,")

# 5. Fix Close button on CAD Inspector (? -> ✕)
content = content.replace('title="Close Inspector"\n                                        >\n                                            ?',
                          'title="Close Inspector"\n                                        >\n                                            ✕')

# 6. Ensure strict underground click isolation:
# Add window._utilityJustClicked timestamp inside handleUtilityClick
util_click_old = '''                            if (e.originalEvent) {
                                e.originalEvent.stopPropagation();
                            }'''

util_click_new = '''                            window._utilityJustClicked = Date.now();
                            if (e.originalEvent) {
                                e.originalEvent.stopPropagation();
                            }'''
if util_click_old in content and 'window._utilityJustClicked = Date.now();' not in content:
    content = content.replace(util_click_old, util_click_new)

# In osm-buildings-3d click handler:
bld_click_old = '''                    map.on('click', 'osm-buildings-3d', async (e) => {
                        if (window.isUndergroundModeActive || !e.features || !e.features.length) return;'''

bld_click_new = '''                    map.on('click', 'osm-buildings-3d', async (e) => {
                        if (window.isUndergroundModeActive) return;
                        if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;
                        if (!e.features || !e.features.length) return;'''

if bld_click_old in content:
    content = content.replace(bld_click_old, bld_click_new)

# In buildings-3d click handler:
bld3d_click_old = '''                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return;'''

bld3d_click_old_full = '''                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return; // STRICT LOCK: No building selection in underground mode!'''

bld3d_click_new = '''                        map.on('click', 'buildings-3d', (e) => {
                            if (window.isUndergroundModeActive) return;
                            if (window._utilityJustClicked && (Date.now() - window._utilityJustClicked < 600)) return;'''

if bld3d_click_old_full in content:
    content = content.replace(bld3d_click_old_full, bld3d_click_new)

# 7. Upgrade the Search Bar UI and Click Action
old_search_ui = '''                                {/* Center Search Bar */}
                                <div style={{ position: 'relative', width: 340 }}>
                                    <div style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: '#9DB2C7', display: 'flex', pointerEvents: 'none' }}>
                                        <IconSearch />
                                    </div>
                                    <input
                                        type="text"
                                        value={searchQuery}
                                        onChange={(e) => handleSearch(e.target.value)}
                                        placeholder="Search building, street, folio, or 3D-VPID..."
                                        style={{
                                            width: '100%', background: 'rgba(255, 255, 255, 0.12)',
                                            border: '1px solid rgba(255, 255, 255, 0.22)', borderRadius: 4,
                                            padding: '6px 12px 6px 30px', color: '#fff', fontSize: 11.5, outline: 'none'
                                        }}
                                    />
                                    {searchResults.length > 0 && (
                                        <div style={{
                                            position: 'absolute', top: 40, left: 0, right: 0, maxHeight: 280, overflowY: 'auto',
                                            zIndex: 100, padding: 6, background: '#FFFFFF', border: '1px solid #D5DCE3',
                                            borderRadius: 4, boxShadow: '0 8px 24px rgba(0,0,0,0.2)'
                                        }}>
                                            {searchResults.map(b => (
                                                <div
                                                    key={b.properties.spatial_id || b.properties.building_id}
                                                    onClick={() => {
                                                        setSelectedBuilding(b);
                                                        setSearchResults([]);
                                                        setSearchQuery('');
                                                        if (window.mapInstance && b.geometry) {
                                                            const ring = b.geometry.coordinates[0];
                                                            if (ring && ring.length) {
                                                                window.mapInstance.flyTo({
                                                                    center: ring[0],
                                                                    zoom: 16.5,
                                                                    pitch: 62,
                                                                    duration: 1200
                                                                });
                                                            }
                                                        }
                                                        handleOpenTwin(b);
                                                    }}
                                                    style={{
                                                        padding: '7px 9px', borderRadius: 3, cursor: 'pointer',
                                                        borderBottom: '1px solid #F1F5F9', color: '#20364A'
                                                    }}
                                                    onMouseEnter={(e) => e.currentTarget.style.background = '#F0F7FF'}
                                                    onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
                                                >
                                                    <div style={{ fontWeight: 600, fontSize: 11.5 }}>
                                                        {b.properties.name || b.properties.street || 'Dublin Structure'}
                                                    </div>
                                                    <div style={{ fontSize: 10, color: '#64748B' }}>
                                                        {b.properties.street || 'Metropolitan Dublin'} ? {b.properties.levels || 5} Floors ({b.properties.height_m || 18}m)
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>'''

new_search_ui = '''                                {/* Center Search Bar */}
                                <div style={{ position: 'relative', width: 380 }}>
                                    <div style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: '#38bdf8', display: 'flex', pointerEvents: 'none' }}>
                                        <IconSearch />
                                    </div>
                                    <input
                                        type="text"
                                        value={searchQuery}
                                        onChange={(e) => handleSearch(e.target.value)}
                                        placeholder="Search Google HQ, Meta, tech offices, streets, folios..."
                                        style={{
                                            width: '100%', background: 'rgba(15, 23, 42, 0.75)',
                                            border: '1px solid rgba(56, 189, 248, 0.45)', borderRadius: 6,
                                            padding: '7px 12px 7px 32px', color: '#f8fafc', fontSize: 12, outline: 'none',
                                            boxShadow: '0 2px 8px rgba(0,0,0,0.25)'
                                        }}
                                    />
                                    {searchResults.length > 0 && (
                                        <div style={{
                                            position: 'absolute', top: 42, left: 0, right: 0, maxHeight: 360, overflowY: 'auto',
                                            zIndex: 100, padding: 6, background: 'rgba(15, 23, 42, 0.96)', border: '1px solid rgba(56, 189, 248, 0.35)',
                                            borderRadius: 8, boxShadow: '0 12px 36px rgba(0,0,0,0.6)', backdropFilter: 'blur(16px)'
                                        }}>
                                            {searchResults.map(b => (
                                                <div
                                                    key={b.properties.spatial_id || b.properties.building_id || b.id}
                                                    onClick={() => {
                                                        const p = b.properties || {};
                                                        setSelectedBuilding(b);
                                                        setSearchResults([]);
                                                        setSearchQuery('');

                                                        // 1. Highlight on 3D Map
                                                        if (window.highlightBuildingOnMap) {
                                                            window.highlightBuildingOnMap(b);
                                                        }

                                                        // 2. Select Overview Card with Authoritative Data
                                                        if (window.appBridge && window.appBridge.selectBuildingOverview) {
                                                            window.appBridge.selectBuildingOverview(b);
                                                        }

                                                        // 3. Cinematic 3D FlyTo
                                                        if (window.mapInstance) {
                                                            let center = null;
                                                            if (p.centroid_lon && p.centroid_lat) {
                                                                center = [p.centroid_lon, p.centroid_lat];
                                                            } else if (b.geometry && b.geometry.coordinates) {
                                                                if (b.geometry.type === 'Polygon' && b.geometry.coordinates[0]) {
                                                                    center = b.geometry.coordinates[0][0];
                                                                } else if (b.geometry.type === 'MultiPolygon' && b.geometry.coordinates[0]?.[0]) {
                                                                    center = b.geometry.coordinates[0][0][0];
                                                                }
                                                            }
                                                            if (center) {
                                                                window.mapInstance.flyTo({
                                                                    center: center,
                                                                    zoom: 17.6,
                                                                    pitch: 65,
                                                                    bearing: -22,
                                                                    duration: 1500,
                                                                    essential: true
                                                                });
                                                            }
                                                        }
                                                    }}
                                                    style={{
                                                        padding: '8px 10px', borderRadius: 5, cursor: 'pointer',
                                                        borderBottom: '1px solid rgba(255, 255, 255, 0.06)', color: '#f8fafc',
                                                        transition: 'background 0.15s ease'
                                                    }}
                                                    onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(56, 189, 248, 0.15)'}
                                                    onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
                                                >
                                                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 6 }}>
                                                        <span style={{ fontWeight: 700, fontSize: 12.5, color: '#ffffff' }}>
                                                            {b.properties.name || b.properties.street || 'Dublin Property'}
                                                        </span>
                                                        <span style={{
                                                            fontSize: 9, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.4px',
                                                            padding: '2px 5px', borderRadius: 3,
                                                            background: b.properties.badge === 'Corporate Tech HQ' ? 'rgba(37, 99, 235, 0.35)' : 'rgba(255, 255, 255, 0.12)',
                                                            color: b.properties.badge === 'Corporate Tech HQ' ? '#60a5fa' : '#94a3b8'
                                                        }}>
                                                            {b.properties.badge || 'Structure'}
                                                        </span>
                                                    </div>
                                                    <div style={{ fontSize: 10.5, color: '#94a3b8', marginTop: 3 }}>
                                                        {b.properties.address || b.properties.full_address || b.properties.street || 'Dublin Metropolitan Region'}
                                                    </div>
                                                    <div style={{ fontSize: 9.5, color: '#38bdf8', marginTop: 2, display: 'flex', gap: 10 }}>
                                                        <span>🏢 {b.properties.levels || b.properties.floors || 4} Floors ({b.properties.height_m || 15}m)</span>
                                                        {b.properties.eircode && <span>📍 {b.properties.eircode}</span>}
                                                        {b.properties.cadastral_folio && <span>📜 {b.properties.cadastral_folio}</span>}
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>'''

# Replace search UI safely
search_div_target = re.compile(r'\{\/\* Center Search Bar \*\/.*?<\/div>\s*<\/div>\s*<\/div>', re.DOTALL)
# Or direct string replacement if matching
if '{/* Center Search Bar */}' in content:
    # Find the block starting at {/* Center Search Bar */} until {/* Right Controls & Underground Mode Toggle */}
    idx1 = content.find('{/* Center Search Bar */}')
    idx2 = content.find('{/* Right Controls & Underground Mode Toggle */}')
    if idx1 != -1 and idx2 != -1:
        # replace the segment
        content = content[:idx1] + new_search_ui.strip() + "\n\n                                " + content[idx2:]
        print("Replaced search UI successfully!")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Saved updated frontend/index.html!")
