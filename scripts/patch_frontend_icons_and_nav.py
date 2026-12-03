import re
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
INDEX_PATH = BASE_DIR / "frontend" / "index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Replace corrupted characters in CAD inspector
content = content.replace('?? Statutory Protection & Easement Zone', '🛡️ Statutory Protection & Easement Zone')
content = content.replace('? SCADA Telemetry & Health Metrics', '📡 SCADA Telemetry & Health Metrics')
content = content.replace('<span>?</span>\n                                                <span>Tilt Subsurface</span>',
                          '<span>📐</span>\n                                                <span>Tilt Subsurface</span>')
content = content.replace('<span>?</span>\n                                                <span>Copy Ref</span>',
                          '<span>📋</span>\n                                                <span>Copy Ref</span>')

# Upgrade Floating Navigation Controls with 3D Presets
old_nav = '''                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 62, bearing: -22, duration: 600 })}
                                        style={{ background: 'none', border: 'none', color: '#fff', fontSize: 10.5, fontWeight: 600, padding: '4px 8px', borderRadius: 3, cursor: 'pointer', textAlign: 'left' }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        ? 3D Iso
                                    </button>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 0, bearing: 0, duration: 600 })}
                                        style={{ background: 'none', border: 'none', color: '#fff', fontSize: 10.5, fontWeight: 600, padding: '4px 8px', borderRadius: 3, cursor: 'pointer', textAlign: 'left' }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        ? 2D Cadastre
                                    </button>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 75, bearing: 0, duration: 600 })}
                                        style={{ background: 'none', border: 'none', color: '#fff', fontSize: 10.5, fontWeight: 600, padding: '4px 8px', borderRadius: 3, cursor: 'pointer', textAlign: 'left' }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
                                    >
                                        ?? Front Elevation
                                    </button>'''

new_nav = '''                                    <div style={{ fontSize: 9.5, fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase', letterSpacing: '0.5px', padding: '2px 4px', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: 2 }}>
                                        3D Camera Presets
                                    </div>
                                    <button
                                        onClick={() => window.mapInstance && window.mapInstance.easeTo({ pitch: 65, bearing: -22, duration: 800 })}
                                        style={{ background: 'none', border: 'none', color: '#fff', fontSize: 11, fontWeight: 600, padding: '5px 8px', borderRadius: 4, cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 6 }}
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

if old_nav in content:
    content = content.replace(old_nav, new_nav)
    print("Replaced navigation controls with 3D Camera Presets successfully!")
else:
    print("Could not match old_nav string.")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Saved frontend/index.html!")
