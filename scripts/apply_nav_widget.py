import re

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = re.compile(r'<div style=\{\{\s*background:\s*\'rgba\(28,\s*40,\s*54,\s*0\.92\)\'.*?Front Elevation\s*<\/button>', re.DOTALL)

replacement = '''<div style={{
                                    background: 'rgba(15, 23, 42, 0.95)', border: '1px solid rgba(56, 189, 248, 0.35)',
                                    borderRadius: 8, padding: '8px 10px', display: 'flex', flexDirection: 'column', gap: 5,
                                    backdropFilter: 'blur(16px)', boxShadow: '0 8px 24px rgba(0,0,0,0.5)'
                                }}>
                                    <div style={{ fontSize: 9.5, fontWeight: 800, color: '#38bdf8', textTransform: 'uppercase', letterSpacing: '0.6px', paddingBottom: 4, borderBottom: '1px solid rgba(255,255,255,0.08)', marginBottom: 2 }}>
                                        3D Camera Presets
                                    </div>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 65, bearing: -22, duration: 800 })}
                                        style={{ background: 'none', border: 'none', color: '#f8fafc', fontSize: 11, fontWeight: 600, padding: '5px 8px', borderRadius: 4, cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 6 }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(56,189,248,0.18)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        <span>🏢</span> <span>3D Perspective (65°)</span>
                                    </button>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 0, bearing: 0, duration: 800 })}
                                        style={{ background: 'none', border: 'none', color: '#cbd5e1', fontSize: 11, fontWeight: 600, padding: '5px 8px', borderRadius: 4, cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 6 }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        <span>🗺️</span> <span>2D Top-Down (0°)</span>
                                    </button>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.flyTo({ center: [-6.2377, 53.3400], zoom: 17.2, pitch: 66, bearing: -24, duration: 1600, essential: true })}
                                        style={{ background: 'none', border: 'none', color: '#60a5fa', fontSize: 11, fontWeight: 700, padding: '5px 8px', borderRadius: 4, cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 6 }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(37,99,235,0.22)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        <span>⚡</span> <span>Silicon Docks (Google/Meta)</span>
                                    </button>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.flyTo({ center: [-6.2600, 53.3485], zoom: 16.8, pitch: 62, bearing: -15, duration: 1600, essential: true })}
                                        style={{ background: 'none', border: 'none', color: '#34d399', fontSize: 11, fontWeight: 700, padding: '5px 8px', borderRadius: 4, cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 6 }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(16,185,129,0.22)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        <span>🏛️</span> <span>City Centre (Spire/Trinity)</span>
                                    </button>'''

text = pattern.sub(replacement, text)

with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Applied 3D Camera Presets navigation widget!")
