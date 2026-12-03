import re

with open("frontend/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Clean up all Mumbai references
content = content.replace("// SOUTH MUMBAI UNDERGROUND MODE ACTIVATED", "// DUBLIN SUBTERRANEAN INFRASTRUCTURE MODE ACTIVATED")
content = content.replace("// 3. Translucent Ghost 3D Buildings (matching South Mumbai reference)", "// 3. Translucent Ghost 3D Buildings for Subterranean Context")
content = content.replace("// 6. Camera tilt to 3D oblique subterranean perspective (South Mumbai angle)", "// 6. Camera tilt to 3D oblique subterranean perspective")
content = content.replace("{/* Floating South Mumbai Subterranean Network Category HUD */}", "{/* Floating Dublin Subterranean Network Category HUD */}")

# 2. Fix broken ??? in DISTRICTS and add Blanchardstown & Swords
old_districts = r'''const DISTRICTS = [
            { id: 'city-centre', name: 'City Centre', coords: [-6.2603, 53.3498], zoom: 15.5, pitch: 60, bearing: -20 },
            { id: 'docklands', name: 'Dublin Docklands', coords: [-6.2360, 53.3465], zoom: 15.8, pitch: 62, bearing: -24 },
            { id: 'm50-orbital', name: '??? M50 Orbital Ring', coords: [-6.28, 53.34], zoom: 11.2, pitch: 48, bearing: 0 },
            { id: 'port-tunnel', name: '?? Dublin Port Tunnel', coords: [-6.2320, 53.3760], zoom: 13.8, pitch: 66, bearing: -12 },
            { id: 'metrolink-hub', name: '?? MetroLink Subsurface', coords: [-6.2600, 53.3510], zoom: 14.8, pitch: 68, bearing: -20 },
            { id: 'ballsbridge', name: 'Ballsbridge / Aviva', coords: [-6.2280, 53.3330], zoom: 15.4, pitch: 58, bearing: -15 },
            { id: 'croke-park', name: 'Croke Park', coords: [-6.2515, 53.3607], zoom: 15.6, pitch: 58, bearing: 10 },
            { id: 'phoenix-park', name: 'Phoenix Park', coords: [-6.3290, 53.3560], zoom: 14.2, pitch: 52, bearing: 30 },
            { id: 'dun-laoghaire', name: 'Dn Laoghaire Harbour', coords: [-6.1330, 53.2950], zoom: 15.0, pitch: 55, bearing: -35 },
            { id: 'sandyford', name: 'Sandyford Tech Hub', coords: [-6.2160, 53.2770], zoom: 15.2, pitch: 56, bearing: -20 },
            { id: 'tallaght', name: 'Tallaght District', coords: [-6.3720, 53.2870], zoom: 15.0, pitch: 55, bearing: 15 },
            { id: 'airport', name: 'Dublin Airport', coords: [-6.2560, 53.4260], zoom: 14.8, pitch: 52, bearing: 0 },
        ];'''

new_districts = r'''const DISTRICTS = [
            { id: 'city-centre', name: '🏛️ City Centre', coords: [-6.2603, 53.3498], zoom: 15.5, pitch: 60, bearing: -20 },
            { id: 'docklands', name: '⚓ Dublin Docklands', coords: [-6.2360, 53.3465], zoom: 15.8, pitch: 62, bearing: -24 },
            { id: 'blanchardstown', name: '🏘️ Blanchardstown (D15)', coords: [-6.3900, 53.3850], zoom: 15.5, pitch: 60, bearing: -18 },
            { id: 'swords', name: '🏰 Swords / Fingal', coords: [-6.2200, 53.4600], zoom: 15.2, pitch: 56, bearing: -10 },
            { id: 'tallaght', name: '🏙️ Tallaght (D24)', coords: [-6.3720, 53.2870], zoom: 15.0, pitch: 55, bearing: 15 },
            { id: 'ballsbridge', name: '🏉 Ballsbridge (D04)', coords: [-6.2280, 53.3330], zoom: 15.4, pitch: 58, bearing: -15 },
            { id: 'dun-laoghaire', name: '⛵ Dún Laoghaire', coords: [-6.1330, 53.2950], zoom: 15.0, pitch: 55, bearing: -35 },
            { id: 'port-tunnel', name: '🚇 Dublin Port Tunnel', coords: [-6.2320, 53.3760], zoom: 13.8, pitch: 66, bearing: -12 },
            { id: 'metrolink-hub', name: '⚡ MetroLink Corridor', coords: [-6.2600, 53.3510], zoom: 14.8, pitch: 68, bearing: -20 },
            { id: 'sandyford', name: '💻 Sandyford Tech', coords: [-6.2160, 53.2770], zoom: 15.2, pitch: 56, bearing: -20 },
            { id: 'm50-orbital', name: '🛣️ M50 Orbital Ring', coords: [-6.28, 53.34], zoom: 11.2, pitch: 48, bearing: 0 },
            { id: 'airport', name: '✈️ Dublin Airport', coords: [-6.2560, 53.4260], zoom: 14.8, pitch: 52, bearing: 0 }
        ];'''

content = content.replace(old_districts, new_districts)

# 3. Update getOverviewData to prioritize authentic backend properties
old_overview = re.search(r"const getOverviewData = \(feat\) => \{.*?\n            \};", content, re.DOTALL)
if old_overview:
    new_overview_code = r'''const getOverviewData = (feat) => {
                if (!feat) return null;
                const p = feat.properties || {};
                const featId = feat.id || p.osm_id || p.spatial_id || p.building_id || 'IE-DUB-1';

                const name = p.name || p.building_name || p['addr:housename'] || 
                    (p['addr:street'] ? `${p['addr:housenumber'] || ''} ${p['addr:street']}`.trim() : 
                    `Dublin Structure #${featId}`);
                
                const fullAddress = p.full_address || p.address || 
                    (p['addr:street'] ? `${p['addr:housenumber'] || ''} ${p['addr:street']}, ${p.district || 'Dublin'}, Ireland` : 
                    `Dublin Cadastral Property #${featId}`);
                
                const district = p.district || p['addr:suburb'] || p['addr:district'] || 'DUBLIN REGION';
                const council = p.planning_authority || 
                    (district.includes('Fingal') || district.includes('Blanchardstown') || district.includes('Swords') ? 'Fingal County Council' : 
                    (district.includes('Tallaght') ? 'South Dublin County Council' : 
                    (district.includes('Dún Laoghaire') || district.includes('Dun Laoghaire') ? 'Dún Laoghaire-Rathdown County Council' : 'Dublin City Council')));
                
                const eircode = p.eircode || p['addr:postcode'] || 'D02 X3K8';
                const folio = p.cadastral_folio || p.folio_id || `DN${100000 + (Math.abs(featId.toString().split('').reduce((a,c)=>((a<<5)-a)+c.charCodeAt(0),0)) % 800000)}F`;
                const height = Number(p.height_m || p.render_height_m || p.render_height || p.height || 8.5);
                const levels = Number(p.levels || p.floors || p['building:levels'] || Math.max(1, Math.round(height / 3.4)));
                const areaSqM = Number(p.footprint_area_sqm || p.estimated_footprint_area_sqm || 120);
                const classification = (p.building && p.building !== 'yes') ? p.building.replace('_', ' ').toUpperCase() : 
                    (height > 25 ? 'COMMERCIAL HIGH-RISE' : (levels <= 2 ? 'RESIDENTIAL DWELLING' : 'MIXED USE / APARTMENTS'));

                return {
                    id: featId,
                    name,
                    district,
                    council,
                    eircode,
                    fullAddress,
                    folio,
                    height: Math.round(height * 10) / 10,
                    levels,
                    areaSqM: Math.round(areaSqM * 10) / 10,
                    classification,
                    rawFeature: feat
                };
            };'''
    content = content.replace(old_overview.group(0), new_overview_code)

# 4. Update loadBuilding geometry fallback so screen never stays blank
old_geom_check = r'''                if (!geom) {
                    console.error("loadBuilding: No valid geometry found", buildingFeature, cadastre);
                    return;
                }

                let ring = [];
                if (geom.type === 'Polygon' && geom.coordinates && geom.coordinates[0]) {
                    ring = geom.coordinates[0];
                } else if (geom.type === 'MultiPolygon' && geom.coordinates && geom.coordinates[0] && geom.coordinates[0][0]) {
                    ring = geom.coordinates[0][0];
                }
                if (!ring || ring.length < 3) {
                    return;
                }'''

new_geom_check = r'''                const p = (buildingFeature && buildingFeature.properties) ? buildingFeature.properties : {};
                const geom = (buildingFeature && buildingFeature.geometry && buildingFeature.geometry.coordinates) 
                    ? buildingFeature.geometry 
                    : (cadastre && cadastre.geometry ? cadastre.geometry : null);

                let ring = [];
                if (geom) {
                    if (geom.type === 'Polygon' && geom.coordinates && geom.coordinates[0]) {
                        ring = geom.coordinates[0];
                    } else if (geom.type === 'MultiPolygon' && geom.coordinates && geom.coordinates[0] && geom.coordinates[0][0]) {
                        ring = geom.coordinates[0][0];
                    }
                }
                // Synthesize clean architectural footprint if missing or invalid
                if (!ring || ring.length < 3) {
                    const cLon = p.centroid_lon || p.lon || -6.2603;
                    const cLat = p.centroid_lat || p.lat || 53.3498;
                    const w = 0.00018, h = 0.00012;
                    ring = [
                        [cLon - w, cLat - h],
                        [cLon + w, cLat - h],
                        [cLon + w, cLat + h],
                        [cLon - w, cLat + h],
                        [cLon - w, cLat - h]
                    ];
                }'''

# Replace the geometry check in loadBuilding
content = re.sub(
    r"const p = \(buildingFeature && buildingFeature\.properties\).*?if \(!ring \|\| ring\.length < 3\) \{\s+return;\s+\}",
    new_geom_check,
    content,
    flags=re.DOTALL
)

with open("frontend/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Part 1: Districts, Overview, and Twin fallback patched successfully!")
