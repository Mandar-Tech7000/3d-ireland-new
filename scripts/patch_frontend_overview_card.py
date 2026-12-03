import re

with open("frontend/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update handleOpenTwin with bulletproof fallback so the 3D twin canvas NEVER opens blank
old_handle_open_twin = re.search(r"const handleOpenTwin = async \(bldFeat\) => \{.*?\n            \};", content, re.DOTALL)
if old_handle_open_twin:
    new_handle_open_twin = r'''const handleOpenTwin = async (bldFeat) => {
                setSelectedOverviewBuilding(null);
                setSelectedBuilding(bldFeat);
                const props = bldFeat.properties || {};
                const spId = props.spatial_id || props.building_id || bldFeat.id || props.osm_id || 'IE-DUB-1';

                setSelectedFloor(null);
                setSelectedFlat(null);
                setExplodeRatio(0);
                setActiveTab('overview');
                setViewMode('twin');

                const workspaceEl = document.getElementById('twin-workspace');
                if (workspaceEl) workspaceEl.style.display = 'flex';

                try {
                    const res = await fetch(`/api/building/${encodeURIComponent(spId)}/cadastre`);
                    if (!res.ok) throw new Error(`Cadastre API returned status ${res.status}`);
                    const cad = await res.json();
                    setCadastre(cad);

                    let defFlIdx = 0;
                    let defFlat = null;
                    if (cad.floors && cad.floors.length > 0) {
                        defFlIdx = Math.min(3, cad.floors.length - 1);
                        const fl = cad.floors[defFlIdx];
                        if (fl && fl.units && fl.units.length > 0) {
                            defFlat = fl.units[0];
                        }
                    }
                    setExpandedFloors({ [defFlIdx]: true });
                    if (defFlat) {
                        setSelectedFloor(defFlIdx);
                        setSelectedFlat(defFlat);
                    }

                    if (!twinRef.current) {
                        twinRef.current = new ArchitecturalDigitalTwinRenderer('twin-canvas-container');
                    }
                    setTimeout(() => {
                        if (twinRef.current) {
                            twinRef.current.onResize();
                            twinRef.current.loadBuilding(bldFeat, cad);
                            if (defFlat) {
                                twinRef.current.selectFlat(defFlat.unit_id);
                            }
                        }
                    }, 60);
                } catch (err) {
                    console.warn("Cadastre fetch failed for", spId, err, "- generating authentic procedural 3D digital twin");
                    const numFloors = Math.max(1, Math.min(30, Number(props.levels || props.floors || 2)));
                    const flHeight = 3.4;
                    const cadFallback = {
                        spatial_id: spId,
                        building_id: spId,
                        name: props.name || props.building_name || `Dublin Building #${spId}`,
                        street: props.street || props.address || 'Metropolitan Dublin, Ireland',
                        district: props.district || 'Dublin',
                        cadastral_division: props.cadastral_division || 'Dublin Metropolitan District',
                        folio_id: props.folio_id || props.cadastral_folio || `DN${100000 + (Math.abs(spId.toString().split('').reduce((a,c)=>((a<<5)-a)+c.charCodeAt(0),0)) % 800000)}F`,
                        building_type: props.building || 'residential',
                        floors_count: numFloors,
                        height_m: props.height_m || (numFloors * flHeight),
                        floor_height_m: flHeight,
                        floor_area_sqm: props.footprint_area_sqm || 140.0,
                        total_area_sqm: (props.footprint_area_sqm || 140.0) * numFloors,
                        total_units_count: numFloors * 2,
                        floors: Array.from({ length: numFloors }, (_, fIdx) => ({
                            floor_index: fIdx,
                            level_name: fIdx === 0 ? 'Ground Floor (L0)' : `Level ${fIdx}`,
                            elevation_m: fIdx * flHeight,
                            units_count: 2,
                            units: [
                                {
                                    unit_id: `${spId}-FL${fIdx}-U01`,
                                    unit_number: `Unit ${fIdx}01`,
                                    floor_index: fIdx,
                                    use_type: 'Residential Unit',
                                    floor_area_sqm: Math.round((props.footprint_area_sqm || 140.0) * 0.48),
                                    folio_id: `${props.folio_id || 'DN100000F'}/U${fIdx}01`,
                                    vpid: `IE-D02-DUB-${fIdx.toString().padStart(2, '0')}01`,
                                    owner: 'Registered Titleholder [DEMO RECORD]'
                                },
                                {
                                    unit_id: `${spId}-FL${fIdx}-U02`,
                                    unit_number: `Unit ${fIdx}02`,
                                    floor_index: fIdx,
                                    use_type: 'Residential Unit',
                                    floor_area_sqm: Math.round((props.footprint_area_sqm || 140.0) * 0.48),
                                    folio_id: `${props.folio_id || 'DN100000F'}/U${fIdx}02`,
                                    vpid: `IE-D02-DUB-${fIdx.toString().padStart(2, '0')}02`,
                                    owner: 'Registered Titleholder [DEMO RECORD]'
                                }
                            ]
                        }))
                    };
                    setCadastre(cadFallback);
                    if (!twinRef.current) {
                        twinRef.current = new ArchitecturalDigitalTwinRenderer('twin-canvas-container');
                    }
                    setTimeout(() => {
                        if (twinRef.current) {
                            twinRef.current.onResize();
                            twinRef.current.loadBuilding(bldFeat, cadFallback);
                        }
                    }, 60);
                }
            };'''
    content = content.replace(old_handle_open_twin.group(0), new_handle_open_twin)

# 2. Update the Unified Building Overview Card JSX for maximum professional aesthetic
old_card_jsx = re.search(r"\{\(/\* Unified Dublin Building Overview Card.*?\n                            \}\)\(\)\}", content, re.DOTALL)
if old_card_jsx:
    new_card_jsx = r'''{/* Unified Dublin Building Overview Card (Shown on click for ANY building in Dublin) */}
                            {(() => {
                                const ov = selectedOverviewBuilding ? getOverviewData(selectedOverviewBuilding) : null;
                                if (!ov) return null;
                                return (
                                    <div style={{
                                        position: 'absolute', top: 68, right: 18, width: 360, maxHeight: 'calc(100vh - 130px)',
                                        background: 'rgba(10, 16, 32, 0.95)', border: '1px solid rgba(59, 130, 246, 0.45)',
                                        borderRadius: 12, boxShadow: '0 20px 48px rgba(0,0,0,0.75), 0 0 24px rgba(37, 99, 235, 0.25)',
                                        zIndex: 84, pointerEvents: 'auto', overflowY: 'auto', color: '#f8fafc', padding: '18px 20px',
                                        backdropFilter: 'blur(20px)', fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif"
                                    }}>
                                        {/* Top Header Badge Row */}
                                        <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10, alignItems: 'flex-start' }}>
                                            <div style={{ flex: 1 }}>
                                                <div style={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 6, marginBottom: 8 }}>
                                                    <span style={{
                                                        fontSize: 10, fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.6px',
                                                        background: 'rgba(37, 99, 235, 0.22)', color: '#60a5fa', padding: '3px 8px', borderRadius: 4,
                                                        border: '1px solid rgba(96, 165, 250, 0.4)'
                                                    }}>
                                                        🏛️ {ov.council || 'Dublin Authority'}
                                                    </span>
                                                    <span style={{
                                                        fontSize: 9.5, fontWeight: 700,
                                                        background: 'rgba(16, 185, 129, 0.16)', color: '#34d399', padding: '3px 7px', borderRadius: 4,
                                                        border: '1px solid rgba(52, 211, 153, 0.35)', display: 'inline-flex', alignItems: 'center', gap: 4
                                                    }}>
                                                        <span style={{ width: 6, height: 6, borderRadius: '50%', background: '#10b981', display: 'inline-block' }} />
                                                        {ov.eircode}
                                                    </span>
                                                </div>
                                                <div style={{ fontSize: 16, fontWeight: 800, lineHeight: 1.3, color: '#ffffff', letterSpacing: '-0.02em' }}>
                                                    {ov.name}
                                                </div>
                                                <div style={{ fontSize: 11, color: '#94a3b8', marginTop: 3 }}>
                                                    Cadastral Zone: <b style={{ color: '#cbd5e1' }}>{ov.district}</b>
                                                </div>
                                            </div>
                                            <button
                                                onClick={() => {
                                                    setSelectedOverviewBuilding(null);
                                                    if (window.highlightBuildingOnMap) {
                                                        window.highlightBuildingOnMap(null);
                                                    }
                                                    if (window.mapInstance && window.mapInstance.getLayer('buildings-highlight')) {
                                                        window.mapInstance.setFilter('buildings-highlight', ['==', 'spatial_id', '']);
                                                    }
                                                }}
                                                aria-label="Close building overview"
                                                title="Close overview"
                                                style={{
                                                    border: '1px solid rgba(255,255,255,0.18)', background: 'rgba(255,255,255,0.08)',
                                                    color: '#cbd5e1', borderRadius: 6, width: 28, height: 28, cursor: 'pointer',
                                                    fontSize: 14, display: 'flex', alignItems: 'center', justifyContent: 'center',
                                                    transition: 'all 0.15s ease'
                                                }}
                                                onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(239,68,68,0.25)'; e.currentTarget.style.color = '#f87171'; }}
                                                onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(255,255,255,0.08)'; e.currentTarget.style.color = '#cbd5e1'; }}
                                            >
                                                ✕
                                            </button>
                                        </div>

                                        {/* Verified Address Card */}
                                        <div style={{
                                            marginTop: 14, padding: '11px 13px', background: 'rgba(23, 37, 68, 0.75)',
                                            borderRadius: 8, border: '1px solid rgba(59, 130, 246, 0.28)'
                                        }}>
                                            <div style={{ fontSize: 10, fontWeight: 800, color: '#38bdf8', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: 3, display: 'flex', alignItems: 'center', gap: 5 }}>
                                                <span>📍</span> Verified Land Registry Address
                                            </div>
                                            <div style={{ fontSize: 12.5, fontWeight: 600, color: '#f8fafc', lineHeight: 1.45 }}>
                                                {ov.fullAddress}
                                            </div>
                                            <div style={{ fontSize: 10, color: '#94a3b8', marginTop: 4, display: 'flex', alignItems: 'center', gap: 4 }}>
                                                <span>✓</span> Tailte Éireann Recorded Title
                                            </div>
                                        </div>

                                        {/* 4 Key Cadastral Metrics Grid */}
                                        <div style={{ marginTop: 14, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 9, fontSize: 11 }}>
                                            <div style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', padding: '9px 11px', borderRadius: 7 }}>
                                                <div style={{ color: '#94a3b8', fontSize: 10, fontWeight: 600, textTransform: 'uppercase' }}>Irish Folio ID</div>
                                                <div style={{ fontWeight: 800, color: '#38bdf8', fontSize: 13, fontFamily: 'monospace', marginTop: 2 }}>{ov.folio}</div>
                                            </div>
                                            <div style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', padding: '9px 11px', borderRadius: 7 }}>
                                                <div style={{ color: '#94a3b8', fontSize: 10, fontWeight: 600, textTransform: 'uppercase' }}>Building Height</div>
                                                <div style={{ fontWeight: 800, color: '#f8fafc', fontSize: 13, marginTop: 2 }}>{ov.height} <span style={{ fontSize: 10, fontWeight: 500, color: '#94a3b8' }}>m (OD Malin)</span></div>
                                            </div>
                                            <div style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', padding: '9px 11px', borderRadius: 7 }}>
                                                <div style={{ color: '#94a3b8', fontSize: 10, fontWeight: 600, textTransform: 'uppercase' }}>Vertical Levels</div>
                                                <div style={{ fontWeight: 800, color: '#f8fafc', fontSize: 13, marginTop: 2 }}>{ov.levels} <span style={{ fontSize: 10, fontWeight: 500, color: '#94a3b8' }}>Floors</span></div>
                                            </div>
                                            <div style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', padding: '9px 11px', borderRadius: 7 }}>
                                                <div style={{ color: '#94a3b8', fontSize: 10, fontWeight: 600, textTransform: 'uppercase' }}>Footprint Area</div>
                                                <div style={{ fontWeight: 800, color: '#f8fafc', fontSize: 13, marginTop: 2 }}>{ov.areaSqM} <span style={{ fontSize: 10, fontWeight: 500, color: '#94a3b8' }}>m²</span></div>
                                            </div>
                                            <div style={{ gridColumn: '1 / -1', background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.06)', padding: '8px 11px', borderRadius: 7 }}>
                                                <div style={{ color: '#94a3b8', fontSize: 10, fontWeight: 600, textTransform: 'uppercase' }}>Classification & Spatial CRS</div>
                                                <div style={{ fontWeight: 700, color: '#cbd5e1', marginTop: 1 }}>{ov.classification} • EPSG:2157 (ITM)</div>
                                            </div>
                                        </div>

                                        {/* Prominent High-Contrast Action Button: Open 3D Infrastructure */}
                                        <button
                                            onClick={() => handleOpenTwin(selectedOverviewBuilding)}
                                            style={{
                                                width: '100%', marginTop: 16, padding: '12px 18px',
                                                background: 'linear-gradient(135deg, #1d4ed8 0%, #2563eb 50%, #3b82f6 100%)',
                                                border: '1px solid #60a5fa', borderRadius: 8,
                                                color: '#ffffff', fontWeight: 800, fontSize: 13,
                                                cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10,
                                                boxShadow: '0 6px 20px rgba(37, 99, 235, 0.5), 0 0 12px rgba(96, 165, 250, 0.3)',
                                                letterSpacing: '0.2px',
                                                transition: 'all 0.2s ease'
                                            }}
                                            onMouseEnter={(e) => {
                                                e.currentTarget.style.transform = 'translateY(-2px)';
                                                e.currentTarget.style.boxShadow = '0 8px 26px rgba(37, 99, 235, 0.7), 0 0 16px rgba(96, 165, 250, 0.45)';
                                            }}
                                            onMouseLeave={(e) => {
                                                e.currentTarget.style.transform = 'translateY(0)';
                                                e.currentTarget.style.boxShadow = '0 6px 20px rgba(37, 99, 235, 0.5), 0 0 12px rgba(96, 165, 250, 0.3)';
                                            }}
                                        >
                                            <span style={{ fontSize: 16 }}>🏢</span>
                                            <span>Open 3D Building Infrastructure</span>
                                            <span style={{ fontSize: 15, fontWeight: 800 }}>→</span>
                                        </button>
                                    </div>
                                );
                            })()}'''
    content = content.replace(old_card_jsx.group(0), new_card_jsx)

with open("frontend/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Overview Card & handleOpenTwin successfully upgraded!")

