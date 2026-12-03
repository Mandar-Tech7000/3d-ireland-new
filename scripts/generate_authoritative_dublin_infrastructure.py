import json
import math
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
ROADS_PATH = BASE_DIR / "data" / "raw" / "dublin_roads.geojson"
OUTPUT_PATH = BASE_DIR / "data" / "raw" / "dublin_utilities.geojson"

MIN_LON, MAX_LON = -6.295, -6.220
MIN_LAT, MAX_LAT = 53.330, 53.362

def in_city_centre(coords):
    if not coords:
        return False
    if isinstance(coords[0], (int, float)):
        return MIN_LON <= coords[0] <= MAX_LON and MIN_LAT <= coords[1] <= MAX_LAT
    for pt in coords:
        if isinstance(pt[0], (int, float)):
            if MIN_LON <= pt[0] <= MAX_LON and MIN_LAT <= pt[1] <= MAX_LAT:
                return True
        elif isinstance(pt[0], list):
            if in_city_centre(pt):
                return True
    return False

def buffer_linestring_to_polygon(coords, width_meters=4.0):
    if len(coords) < 2:
        return None
    lat_scale = 111320.0
    lon_scale = 66600.0
    half_w = max(width_meters / 2.0, 1.2)

    left_pts = []
    right_pts = []

    for i in range(len(coords)):
        if i == 0:
            dx = (coords[1][0] - coords[0][0]) * lon_scale
            dy = (coords[1][1] - coords[0][1]) * lat_scale
        elif i == len(coords) - 1:
            dx = (coords[-1][0] - coords[-2][0]) * lon_scale
            dy = (coords[-1][1] - coords[-2][1]) * lat_scale
        else:
            dx = (coords[i+1][0] - coords[i-1][0]) * lon_scale
            dy = (coords[i+1][1] - coords[i-1][1]) * lat_scale

        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            dist = 1e-6
        nx = -dy / dist
        ny = dx / dist

        offset_lon = (nx * half_w) / lon_scale
        offset_lat = (ny * half_w) / lat_scale

        left_pts.append([round(coords[i][0] + offset_lon, 6), round(coords[i][1] + offset_lat, 6)])
        right_pts.append([round(coords[i][0] - offset_lon, 6), round(coords[i][1] - offset_lat, 6)])

    poly_coords = left_pts + right_pts[::-1] + [left_pts[0]]
    return poly_coords

def make_3d_chamber_polygon(center_lon, center_lat, radius_meters=3.0, sides=8):
    lon_scale = 66600.0
    lat_scale = 111320.0
    ring = []
    for step in range(sides):
        angle = (2 * math.pi * step) / sides
        dx = math.cos(angle) * radius_meters
        dy = math.sin(angle) * radius_meters
        ring.append([round(center_lon + dx / lon_scale, 6), round(center_lat + dy / lat_scale, 6)])
    ring.append(ring[0])
    return ring

def build_city_centre_infrastructure():
    features = []

    def add_pipe(id_, name, label, cat, authority, diam, depth, material, status, color, coords, extra=None):
        props = {
            "id": id_,
            "name": name,
            "label": label,
            "category": cat,
            "authority": authority,
            "nominal_diameter_mm": diam,
            "depth_msl_m": depth,
            "material": material,
            "clearance_status": status,
            "color": color,
            "is_lateral": False,
            "is_manhole": False,
            "is_station_box": False,
            "is_3d_volume": False,
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": name,
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        
        # 1. 2D Centerline
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "LineString",
                "coordinates": coords
            }
        })

        # 2. 3D Volumetric Extrusion
        width_m = max(diam / 1000.0, 2.5) if diam else 3.0
        poly_ring = buffer_linestring_to_polygon(coords, width_meters=width_m)
        if poly_ring:
            vol_props = dict(props)
            vol_props.update({
                "id": f"{id_}-3D",
                "is_3d_volume": True,
                "corridor_height": max(diam / 1000.0, 3.5),
                "corridor_base": 0.0
            })
            features.append({
                "type": "Feature",
                "id": f"{id_}-3D",
                "properties": vol_props,
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [poly_ring]
                }
            })

    def add_manhole(id_, name, cat, authority, diam, depth, color, coord, extra=None):
        props = {
            "id": id_,
            "name": name,
            "label": name,
            "category": cat,
            "authority": authority,
            "nominal_diameter_mm": diam,
            "depth_msl_m": depth,
            "material": "Precast Reinforced Concrete Chamber & Ductile Iron Cover (EN 124 D400)",
            "clearance_status": "Active Statutory Inspection Vault / Access Chamber",
            "color": color,
            "is_lateral": False,
            "is_manhole": True,
            "is_station_box": False,
            "is_3d_volume": False,
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": f"Subsurface Vault: {name}",
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        
        # 1. Point
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "Point",
                "coordinates": coord
            }
        })

        # 2. 3D Shaft
        chamber_ring = make_3d_chamber_polygon(coord[0], coord[1], radius_meters=max(diam / 2000.0, 2.2))
        vol_props = dict(props)
        vol_props.update({
            "id": f"{id_}-3D",
            "is_3d_volume": True,
            "corridor_height": max(depth, 4.5),
            "corridor_base": 0.0
        })
        features.append({
            "type": "Feature",
            "id": f"{id_}-3D",
            "properties": vol_props,
            "geometry": {
                "type": "Polygon",
                "coordinates": [chamber_ring]
            }
        })

    def add_station_box(id_, name, depth, color, coords, extra=None):
        props = {
            "id": id_,
            "name": name,
            "label": name,
            "category": "metro_underground",
            "authority": "Transport Infrastructure Ireland (TII)",
            "nominal_diameter_mm": 24000,
            "depth_msl_m": depth,
            "material": "Diaphragm Walls (D-Wall) & Reinforced Concrete Box Structure",
            "clearance_status": f"Platform: -{depth}m | Concourse: -{depth/2:.1f}m",
            "color": color,
            "is_lateral": False,
            "is_manhole": False,
            "is_station_box": True,
            "is_3d_volume": True,
            "corridor_height": depth,
            "corridor_base": 0.0,
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": f"MetroLink Subterranean Station: {name}",
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "Polygon",
                "coordinates": coords
            }
        })

    print("1. Generating City Centre strategic arterial transmission trunks...")

    # --- 1. METROLINK CITY CENTRE TBM BORE ---
    metro_cc_coords = [
        [-6.2588, 53.3325], [-6.2605, 53.3385], [-6.2575, 53.3465],
        [-6.2600, 53.3525], [-6.2645, 53.3595]
    ]
    add_pipe("METRO-CC-BORE", "MetroLink Rapid Transit (City Centre Subterranean Bore)", "MetroLink City Spine", "metro_underground",
             "Transport Infrastructure Ireland (TII) / NTA", 9500, 22.0, "Precast Steel-Fiber Reinforced Segmental Rings",
             "Automated Grade 4 (GoA4) Driverless Transit", "#a855f7", metro_cc_coords,
             {"flow_capacity": "20,000 Passengers/Hour/Direction", "voltage": "1,500V DC Overhead Rigid Catenary"})

    metro_cc_stations = [
        ("METRO-STN-CHARLEMONT", "Charlemont Metro Station", 19.0, [-6.2588, 53.3325]),
        ("METRO-STN-SSG", "St. Stephen's Green Metro Station", 24.5, [-6.2605, 53.3385]),
        ("METRO-STN-TARA", "Tara Street Liffey Interchange Station", 26.0, [-6.2575, 53.3465]),
        ("METRO-STN-OCONNELL", "O'Connell Street Central Station", 21.0, [-6.2600, 53.3525]),
        ("METRO-STN-MATER", "Mater Hospital Metro Station", 22.5, [-6.2645, 53.3595])
    ]
    for sid, sname, depth, (slon, slat) in metro_cc_stations:
        box_coords = [[
            [slon - 0.0006, slat - 0.0004],
            [slon + 0.0006, slat - 0.0004],
            [slon + 0.0006, slat + 0.0004],
            [slon - 0.0006, slat + 0.0004],
            [slon - 0.0006, slat - 0.0004]
        ]]
        add_station_box(sid, sname, depth, "#a855f7", box_coords)
        add_manhole(f"{sid}-PORTAL", f"{sname} Surface Concourse Portal", "metro_underground",
                    "TII MetroLink", 6000, 14.0, "#a855f7", [slon, slat])

    # --- 2. DUBLIN PORT TUNNEL (City Entrance) ---
    pt_cc_nb = [[-6.2285, 53.3510], [-6.2305, 53.3555], [-6.2335, 53.3620]]
    pt_cc_sb = [[-6.2282, 53.3510], [-6.2302, 53.3555], [-6.2332, 53.3620]]
    add_pipe("PT-NB", "Dublin Port Tunnel (Northbound Tube)", "Port Tunnel NB", "dublin_port_tunnel",
             "Transport Infrastructure Ireland (TII)", 11000, 24.5, "Segmental Reinforced Concrete",
             "Motorway Transit Corridor - Speed 80 km/h", "#00f0ff", pt_cc_nb,
             {"flow_capacity": "3,200 Vehicles/Hour", "operating_pressure": "Atmospheric with Saccardo Ventilation"})
    add_pipe("PT-SB", "Dublin Port Tunnel (Southbound Tube)", "Port Tunnel SB", "dublin_port_tunnel",
             "Transport Infrastructure Ireland (TII)", 11000, 24.5, "Segmental Reinforced Concrete",
             "Motorway Transit Corridor - Speed 80 km/h", "#00f0ff", pt_cc_sb,
             {"flow_capacity": "3,200 Vehicles/Hour", "operating_pressure": "Atmospheric with Saccardo Ventilation"})
    add_manhole("PT-PORTAL-SOUTH", "Port Tunnel South Portal (Dublin Port / East Wall)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 14000, 18.0, "#00f0ff", [-6.2284, 53.3510])

    # --- 3. PHOENIX PARK RAILWAY TUNNEL (Heuston Gateway) ---
    pp_tunnel_coords = [
        [-6.2950, 53.3480], [-6.2940, 53.3505], [-6.2930, 53.3530]
    ]
    add_pipe("IR-PP-TUNNEL", "Phoenix Park Railway Tunnel (City Approach Corridor)", "Rail Tunnel Spine", "rail_tunnel",
             "Iarnród Éireann (Irish Rail)", 7500, 16.5, "Victorian Masonry & Reinforced Concrete Lining",
             "Active Commuter Rail Route to Connolly / Docklands", "#10b981", pp_tunnel_coords,
             {"flow_capacity": "16 Trains/Hour"})

    # --- 4. UISCE ÉIREANN POTABLE WATER TRUNKS ---
    vartry_cc_coords = [
        [-6.2410, 53.3340], [-6.2377, 53.3399], [-6.2250, 53.3440], [-6.2230, 53.3460]
    ]
    add_pipe("WTR-VARTRY-DOCKS", "Vartry Regional Water Aqueduct (Grand Canal to Docklands)", "Vartry Aqueduct", "water_supply",
             "Uisce Éireann (Irish Water)", 1200, 4.2, "Ductile Iron (EN 545) with Polyurethane Lining",
             "Critical Bulk Potable Arterial", "#0ea5e9", vartry_cc_coords,
             {"flow_capacity": "120,000 m³/day", "operating_pressure": "12.5 Bar Dynamic Head"})

    docks_water_coords = [
        [-6.2440, 53.3400], [-6.2377, 53.3399], [-6.2364, 53.3393],
        [-6.2370, 53.3435], [-6.2410, 53.3440], [-6.2440, 53.3400]
    ]
    add_pipe("WTR-DOCKS-LOOP", "Silicon Docks High-Capacity Potable Loop (Barrow St & Grand Canal)", "Silicon Docks Water Loop", "water_supply",
             "Uisce Éireann (Irish Water)", 450, 2.2, "PE100 SDR11 Polyethylene (EN 12201)",
             "Dedicated High-Density Tech Corridor Supply", "#0ea5e9", docks_water_coords,
             {"flow_capacity": "18,000 m³/day", "operating_pressure": "6.0 Bar Dynamic Head"})

    # --- 5. DRAINAGE, FLOOD RELIEF & LIFFEY SIPHONS ---
    poddle_cc_coords = [
        [-6.2750, 53.3370], [-6.2680, 53.3425], [-6.2674, 53.3429], [-6.2650, 53.3455]
    ]
    add_pipe("DRN-PODDLE-CULVERT", "River Poddle Subterranean Flood Alleviation & Castle Culvert", "Poddle Storm Culvert", "drainage_trunk",
             "Office of Public Works (OPW) / DCC Drainage", 1800, 5.2, "Precast Reinforced Box Culvert",
             "Major Stormwater Flood Relief Conduit (Under Dublin Castle)", "#10b981", poddle_cc_coords,
             {"flow_capacity": "45.0 m³/s Peak Storm Runoff", "operating_pressure": "Gravity Relief"})

    liffey_siphons = [
        ("DRN-LIFFEY-SIPHON-1", "River Liffey Sub-aqueous Drainage Siphon (Grand Canal Dock to North Wall Quay)", [-6.2380, 53.3445], [-6.2385, 53.3475]),
        ("DRN-LIFFEY-SIPHON-2", "River Liffey Sub-aqueous Utility Siphon (Tara St to Custom House Quay)", [-6.2550, 53.3472], [-6.2545, 53.3488]),
        ("DRN-LIFFEY-SIPHON-3", "River Liffey Sub-aqueous Siphon (Church St to Father Mathew Bridge)", [-6.2735, 53.3458], [-6.2738, 53.3472])
    ]
    for lsid, lsname, c1, c2 in liffey_siphons:
        add_pipe(lsid, lsname, "Liffey Sub-aqueous Siphon", "drainage_trunk",
                 "Uisce Éireann / Dublin City Council", 1200, 12.5, "Twin Welded Steel Encasement with Epoxy Lining",
                 "Riverbed Inverted Siphon", "#10b981", [c1, c2],
                 {"flow_capacity": "60,000 m³/day", "operating_pressure": "Hydrostatic Head Siphon"})

    gc_sewer_cc = [
        [-6.2800, 53.3330], [-6.2550, 53.3320], [-6.2380, 53.3380], [-6.2200, 53.3410]
    ]
    add_pipe("DRN-GRAND-CANAL", "Grand Canal Strategic Interceptor Sewer (City Centre to Ringsend)", "Grand Canal Trunk Sewer", "drainage_trunk",
             "Uisce Éireann (Irish Water) / Dublin City Council", 2400, 7.5, "Segmental Precast Concrete with HDPE Liner",
             "Primary Regional Wastewater Trunk", "#10b981", gc_sewer_cc,
             {"flow_capacity": "350,000 m³/day", "operating_pressure": "Gravity Flow (1:450)"})

    # --- 6. ESB NETWORKS POWER ---
    esb_docks_coords = [
        [-6.2250, 53.3410], [-6.2350, 53.3400], [-6.2377, 53.3399],
        [-6.2410, 53.3440], [-6.2440, 53.3450], [-6.2500, 53.3465]
    ]
    add_pipe("ESB-110KV-DOCKS", "ESB Networks 110kV Silicon Docks & Tech Campus High-Availability Feeder", "Silicon Docks 110kV Feeder", "power_esb",
             "ESB Networks DAC", 350, 2.2, "Copper Core XLPE Cable (IEC 60840) in Sand-Filled Duct Bank",
             "Dedicated Hyperscale Tech Substation Backbone", "#ef4444", esb_docks_coords,
             {"voltage": "110,000V (110kV AC)", "flow_capacity": "150 MVA Continuous"})

    # --- 7. TELECOM & FIBER ---
    dcc_man_coords = [
        [-6.2602, 53.3498], [-6.2575, 53.3465], [-6.2540, 53.3435],
        [-6.2605, 53.3385], [-6.2670, 53.3430], [-6.2602, 53.3498]
    ]
    add_pipe("TEL-DCC-MAN", "Dublin City Council T40 Metropolitan Area Network (City Centre Fiber)", "DCC T40 MAN Fiber", "telecom",
             "Dublin City Council Digital Infrastructure", 160, 1.0, "7-Way Microduct Cluster with 288-Core Single-Mode Fiber",
             "Civic Open-Access Dark Fiber", "#eab308", dcc_man_coords,
             {"flow_capacity": "10 Terabits/s Optical", "voltage": "Passive Optical Network"})

    docks_fiber_coords = [
        [-6.2450, 53.3460], [-6.2410, 53.3440], [-6.2377, 53.3399],
        [-6.2364, 53.3393], [-6.2350, 53.3420], [-6.2380, 53.3450]
    ]
    add_pipe("TEL-DOCKS-FIBER", "Silicon Docks Ultra-Low Latency Tech Fiber (Google, Meta, AWS, Stripe)", "Silicon Docks Fiber Spine", "telecom",
             "INEX / Open Eir / Virgin Media Ireland", 160, 0.9, "12-Way Multi-bore HDPE with Armored 1152-Core Ribbon Fiber",
             "Mission-Critical Hyperscale Cloud Interconnect", "#eab308", docks_fiber_coords,
             {"flow_capacity": "100 Terabits/s Optical Interconnect", "voltage": "Passive Optical Network"})

    print("2. Generating City Centre municipal road utilities...")
    with open(ROADS_PATH, "r", encoding="utf-8") as f:
        roads_data = json.load(f)

    road_count = 0
    manhole_count = 0
    for r in roads_data.get("features", []):
        props = r.get("properties", {})
        geom = r.get("geometry", {})
        rname = props.get("name")
        hw = props.get("highway")
        coords = geom.get("coordinates", [])

        if not coords or len(coords) < 2 or not rname:
            continue
        if "Dublin Road" in rname and hw == "service":
            continue

        road_count += 1
        road_id = props.get("id") or f"R{road_count}"

        # 1. Watermain
        add_pipe(f"WTR-RD-{road_id}", f"{rname} Municipal Watermain", f"{rname} Watermain", "water_supply",
                 "Uisce Éireann (Irish Water)", 250, 1.5, "Ductile Iron (EN 545) / PE100 SDR11",
                 "Municipal Potable Water Distribution", "#0ea5e9", coords,
                 {"flow_capacity": "4,500 m³/day", "operating_pressure": "4.5 Bar Operational Head"})

        # 2. ESB Power Conduit
        add_pipe(f"ESB-RD-{road_id}", f"{rname} Underground Electricity Conduit", f"{rname} ESB Cable", "power_esb",
                 "ESB Networks DAC", 125, 1.0, "Heavy Duty PVC-U 4-Way Conduit Bank",
                 "Low/Medium Voltage Distribution (10kV/400V)", "#ef4444", coords,
                 {"voltage": "10kV / 400V 3-Phase", "flow_capacity": "2.5 MVA Distribution"})

        # 3. Drainage Sewer
        add_pipe(f"DRN-RD-{road_id}", f"{rname} Combined Gravity Sewer", f"{rname} Sewer", "drainage_trunk",
                 "Dublin City Council Drainage / Uisce Éireann", 375, 2.7, "Reinforced Concrete Pipe (BS EN 1916)",
                 "Foul & Storm Combined Gravity Drainage", "#10b981", coords,
                 {"flow_capacity": "15,000 m³/day", "operating_pressure": "Gravity Gradient (1:300)"})

        # 4. Telecom Fiber Duct
        add_pipe(f"TEL-RD-{road_id}", f"{rname} High-Speed Fiber Duct", f"{rname} Fiber Duct", "telecom",
                 "Dublin City Council Digital Infrastructure / Open Eir", 110, 0.8, "4-Way High-Density Polyethylene Duct (HDPE)",
                 "Gigabit FTTH / Business Dark Fiber", "#eab308", coords,
                 {"flow_capacity": "100 Gbps Optical", "voltage": "Passive Optical Duct"})

        # Midpoint manhole
        if hw in ["primary", "secondary", "tertiary", "trunk"] or road_count % 3 == 0:
            manhole_count += 1
            mid_idx = len(coords) // 2
            mid_pt = coords[mid_idx]
            add_manhole(f"MH-RD-{road_id}", f"{rname} Statutory Inspection Chamber", "drainage_trunk",
                        "Dublin City Council Drainage Division", 1200, 2.7, "#10b981", mid_pt)

    print(f"Generated utilities along {road_count} City Centre roads with {manhole_count} inspection chambers.")

    # --- 8. LANDMARK LATERALS ---
    print("3. Generating City Centre landmark 3D lateral connections...")
    landmark_laterals = [
        ("Google European HQ (Google Docks)", [-6.2377, 53.3399], [-6.2377, 53.3400], "power_esb", "ESB Networks Dual-Feed 110kV Substation Feed", 350, 2.2, "#ef4444"),
        ("Google European HQ (Google Docks)", [-6.2377, 53.3399], [-6.2380, 53.3398], "telecom", "INEX 100G Direct Cloud Optical Interconnect", 160, 0.9, "#eab308"),
        ("Google European HQ (Google Docks)", [-6.2377, 53.3399], [-6.2375, 53.3401], "water_supply", "Uisce Éireann Potable Fire Flow Service Main", 250, 1.6, "#0ea5e9"),
        ("Meta EMEA Headquarters (Grand Canal Square)", [-6.2398, 53.3444], [-6.2410, 53.3440], "telecom", "Silicon Docks Hyperscale Optical Fiber Feed", 160, 0.9, "#eab308"),
        ("Meta EMEA Headquarters (Grand Canal Square)", [-6.2398, 53.3444], [-6.2390, 53.3442], "power_esb", "ESB Networks 38kV Redundant Substation Connection", 200, 1.4, "#ef4444"),
        ("Salesforce Tower Dublin", [-6.2346, 53.3475], [-6.2355, 53.3470], "water_supply", "Uisce Éireann High-Rise Booster Potable Feed", 250, 1.8, "#0ea5e9"),
        ("Apple Ireland (One Dockland Central)", [-6.2415, 53.3485], [-6.2410, 53.3480], "telecom", "DCC T40 MAN Enterprise Fiber Connection", 160, 0.9, "#eab308"),
        ("Trinity College Dublin", [-6.2546, 53.3438], [-6.2575, 53.3465], "metro_underground", "MetroLink Tara St Station Pedestrian Subway", 6000, 12.0, "#a855f7"),
        ("Dublin Castle", [-6.2674, 53.3429], [-6.2680, 53.3425], "drainage_trunk", "Historic River Poddle Castle Flood Discharge Sluice", 1800, 5.2, "#10b981"),
        ("Convention Centre Dublin", [-6.2388, 53.3481], [-6.2385, 53.3475], "power_esb", "North Wall 110kV Substation Heavy Power Feed", 300, 2.0, "#ef4444"),
        ("Guinness Storehouse", [-6.2867, 53.3419], [-6.2800, 53.3330], "water_supply", "St. James's Gate Industrial Potable & Brewing Water Main", 600, 3.2, "#0ea5e9"),
        ("General Post Office (GPO)", [-6.2603, 53.3493], [-6.2600, 53.3525], "metro_underground", "MetroLink O'Connell St Direct Sub-surface Concourse Link", 4500, 8.5, "#a855f7"),
        ("Custom House", [-6.2533, 53.3486], [-6.2545, 53.3488], "drainage_trunk", "Liffey Quayside Siphon Connection", 1200, 6.0, "#10b981"),
        ("3Arena / Point Square", [-6.2285, 53.3478], [-6.2280, 53.3475], "power_esb", "North Wall Substation Feeder", 300, 2.0, "#ef4444")
    ]

    for idx, (bname, bpos, pipe_pos, ccat, cname, diam, depth, col) in enumerate(landmark_laterals):
        add_pipe(f"LAT-{idx+1:04d}", f"{bname} - {cname}", f"{bname} Lateral", ccat,
                 "Dublin Statutory Utility Operations", diam, depth, "Direct Building Service Connection Line",
                 "Active Direct Lateral Connection to Building", col, [bpos, pipe_pos],
                 {"is_lateral": True})

    out_geojson = {
        "type": "FeatureCollection",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": features
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out_geojson, f)

    print(f"SUCCESS: Generated {len(features)} City Centre infrastructure features with true 3D volumetric polygons!")
    print(f"Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    build_city_centre_infrastructure()
