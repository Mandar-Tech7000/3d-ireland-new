with open('frontend/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update DISTRICTS
old_districts_start = content.find('const DISTRICTS = [')
old_districts_end = content.find('];\n\n        // --- Main Dublin React Application --- //')

new_districts = '''const DISTRICTS = [
            { id: 'city-centre', name: 'City Centre Core', coords: [-6.2590, 53.3465], zoom: 15.8, pitch: 60, bearing: -20 },
            { id: 'docklands', name: 'Silicon Docks (D02)', coords: [-6.2390, 53.3425], zoom: 16.2, pitch: 64, bearing: -24 },
            { id: 'ifsc', name: 'IFSC & North Wall (D01)', coords: [-6.2420, 53.3490], zoom: 16.0, pitch: 62, bearing: -15 },
            { id: 'temple-bar', name: 'Temple Bar & Castle (D02)', coords: [-6.2670, 53.3435], zoom: 16.2, pitch: 60, bearing: -10 },
            { id: 'grafton-green', name: 'Grafton St & Green (D02)', coords: [-6.2595, 53.3385], zoom: 16.2, pitch: 62, bearing: -15 },
            { id: 'metrolink-hub', name: 'MetroLink Subsurface Core', coords: [-6.2590, 53.3480], zoom: 15.8, pitch: 68, bearing: -20 },
            { id: 'liberties', name: 'The Liberties & Brewery (D08)', coords: [-6.2860, 53.3425], zoom: 16.0, pitch: 60, bearing: -20 },
            { id: 'four-courts', name: 'Four Courts & Smithfield (D07)', coords: [-6.2730, 53.3455], zoom: 16.0, pitch: 60, bearing: 90 },
        ];'''

if old_districts_start != -1 and old_districts_end != -1:
    content = content[:old_districts_start] + new_districts + content[old_districts_end+2:]
    print("Replaced DISTRICTS with Dublin City Centre districts")

# 2. Update Map Initialization center, maxBounds, etc.
old_map_init = '''                    center: [-6.2410, 53.3440],
                    zoom: 15.6,
                    pitch: 62,
                    bearing: -22,
                    maxPitch: 85,
                    antialias: true'''

new_map_init = '''                    center: [-6.2550, 53.3450],
                    zoom: 15.5,
                    pitch: 62,
                    bearing: -22,
                    minZoom: 13.5,
                    maxPitch: 85,
                    antialias: true,
                    maxBounds: [[-6.3200, 53.3150], [-6.2000, 53.3750]]'''

if old_map_init in content:
    content = content.replace(old_map_init, new_map_init, 1)
    print("Updated map center and added maxBounds clamping to City Centre")

# 3. Update Header branding
content = content.replace(
    'DUBLIN 3D DIGITAL TWIN & VERTICAL PROPERTY SYSTEM',
    'DUBLIN CITY CENTRE 3D CADASTRE & DIGITAL TWIN'
)

# Replace any subtitle referring to Whole Dublin
content = content.replace(
    'Whole Dublin Metropolitan Area',
    'Dublin City Council (DCC) • ISO 19152 LADM • Malin Head Datum'
)

with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: Updated frontend/index.html!")

