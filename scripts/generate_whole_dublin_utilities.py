import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UTILITIES_PATH = BASE_DIR / "data" / "raw" / "dublin_utilities.geojson"

def create_features():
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
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": name,
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "LineString",
                "coordinates": coords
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
            "material": "Precast Reinforced Concrete Chamber & Ductile Iron Cover",
            "clearance_status": "Active Inspection Chamber / Sluice Vault",
            "color": color,
            "is_lateral": False,
            "is_manhole": True,
            "is_station_box": False,
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": f"Subsurface Vault: {name}",
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "Point",
                "coordinates": coord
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
            "clearance_status": f"Platform: -{depth}m | Concourse: -{round(depth*0.55, 1)}m",
            "color": color,
            "is_lateral": False,
            "is_manhole": False,
            "is_station_box": True,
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
                "coordinates": [coords]
            }
        })

    def add_lateral(id_, name, bld_name, cat, authority, diam, depth, color, coords, extra=None):
        props = {
            "id": id_,
            "name": name,
            "label": name,
            "category": cat,
            "authority": authority,
            "nominal_diameter_mm": diam,
            "depth_msl_m": depth,
            "material": "High-Density Polyethylene (HDPE) / Ductile Iron",
            "clearance_status": "Building Inflow Service Lateral (Direct Hookup)",
            "color": color,
            "is_lateral": True,
            "is_manhole": False,
            "is_station_box": False,
            "connected_building": bld_name,
            "asset_code": f"IE-DUB-{id_}",
            "corridor_name": f"Service Lateral -> {bld_name}",
            "vertical_datum": "Ordnance Datum Malin Head (OD Malin)"
        }
        if extra:
            props.update(extra)
        features.append({
            "type": "Feature",
            "id": id_,
            "properties": props,
            "geometry": {
                "type": "LineString",
                "coordinates": coords
            }
        })

    # =========================================================================
    # 1. DUBLIN PORT TUNNEL (Twin 11.0m Bores - Northbound & Southbound)
    # =========================================================================
    pt_nb = [
        [-6.2255, 53.3512], [-6.2305, 53.3605], [-6.2335, 53.3725],
        [-6.2360, 53.3850], [-6.2375, 53.3965], [-6.2382, 53.4028]
    ]
    pt_sb = [
        [-6.2248, 53.3512], [-6.2298, 53.3605], [-6.2328, 53.3725],
        [-6.2353, 53.3850], [-6.2368, 53.3965], [-6.2375, 53.4028]
    ]
    add_pipe("PT-NB", "Dublin Port Tunnel (Northbound Tube)", "Port Tunnel NB", "dublin_port_tunnel",
             "Transport Infrastructure Ireland (TII)", 11000, 24.5, "Segmental Reinforced Concrete",
             "Motorway Transit Corridor - Speed 80 km/h", "#00e5ff", pt_nb,
             {"flow_capacity": "3,200 Vehicles/Hour", "operating_pressure": "Atmospheric with Saccardo Ventilation"})
    add_pipe("PT-SB", "Dublin Port Tunnel (Southbound Tube)", "Port Tunnel SB", "dublin_port_tunnel",
             "Transport Infrastructure Ireland (TII)", 11000, 24.5, "Segmental Reinforced Concrete",
             "Motorway Transit Corridor - Speed 80 km/h", "#00e5ff", pt_sb,
             {"flow_capacity": "3,200 Vehicles/Hour", "operating_pressure": "Atmospheric with Saccardo Ventilation"})

    # Port Tunnel Vent Shafts & Portals
    add_manhole("PT-PORTAL-SOUTH", "Port Tunnel South Portal (Dublin Port / East Wall)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 14000, 18.0, "#00e5ff", [-6.2251, 53.3512])
    add_manhole("PT-SHAFT-FAIRVIEW", "Port Tunnel Ventilation Shaft 1 (Fairview Park / Alfie Byrne Rd)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 8000, 26.0, "#00e5ff", [-6.2316, 53.3665])
    add_manhole("PT-SHAFT-GRIFFITH", "Port Tunnel Ventilation Shaft 2 (Griffith Avenue / Drumcondra)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 8000, 28.5, "#00e5ff", [-6.2347, 53.3788])
    add_manhole("PT-SHAFT-WHITEHALL", "Port Tunnel Ventilation Shaft 3 (Whitehall Cross / Collins Ave)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 8000, 25.0, "#00e5ff", [-6.2368, 53.3907])
    add_manhole("PT-PORTAL-NORTH", "Port Tunnel North Portal (Santry / M1 M50 Interchange)", "dublin_port_tunnel",
                "TII Port Tunnel Operations", 14000, 16.0, "#00e5ff", [-6.2378, 53.4028])

    # =========================================================================
    # 2. METROLINK UNDERGROUND TRANSIT (Charlemont to Dublin Airport & Swords)
    # =========================================================================
    metro_main = [
        [-6.2588, 53.3308],  # Charlemont
        [-6.2605, 53.3385],  # St Stephen's Green
        [-6.2575, 53.3465],  # Tara Street / River Liffey Crossing (Deep Underbed)
        [-6.2600, 53.3525],  # O'Connell St Central
        [-6.2645, 53.3595],  # Mater Hospital
        [-6.2730, 53.3695],  # Glasnevin / Cross-City Rail Interchange
        [-6.2650, 53.3830],  # Griffith Park / DCU South
        [-6.2600, 53.3950],  # Ballymun Central
        [-6.2480, 53.4110],  # Dardistown Metro Depot Junction
        [-6.2370, 53.4285],  # Dublin Airport T1 & T2 Underground Terminal
        [-6.2320, 53.4440],  # Fosterstown / Swords South
        [-6.2210, 53.4580]   # Swords Central Estuary
    ]
    add_pipe("METRO-MAIN-BORE", "MetroLink Rapid Transit (Underground High-Speed Bore)", "MetroLink Spine", "metro_underground",
             "Transport Infrastructure Ireland (TII) / NTA", 9500, 22.0, "Precast Steel-Fiber Reinforced Segmental Rings",
             "Automated Grade 4 (GoA4) Driverless Transit", "#a855f7", metro_main,
             {"flow_capacity": "20,000 Passengers/Hour/Direction", "voltage": "1,500V DC Overhead Rigid Catenary"})

    # MetroLink Underground Station Boxes (3D Prisms)
    stn_specs = [
        ("METRO-STN-CHARLEMONT", "Charlemont Metro Station", 19.0, [-6.2595, 53.3304], [-6.2581, 53.3312]),
        ("METRO-STN-SSG", "St. Stephen's Green Metro Station", 25.0, [-6.2612, 53.3380], [-6.2598, 53.3390]),
        ("METRO-STN-TARA", "Tara Street Liffey Interchange Station", 28.0, [-6.2582, 53.3460], [-6.2568, 53.3470]),
        ("METRO-STN-OCONNELL", "O'Connell Street Central Station", 24.0, [-6.2608, 53.3520], [-6.2592, 53.3530]),
        ("METRO-STN-MATER", "Mater Hospital Underground Station", 26.0, [-6.2652, 53.3590], [-6.2638, 53.3600]),
        ("METRO-STN-GLASNEVIN", "Glasnevin Rail Interchange Station", 22.0, [-6.2738, 53.3690], [-6.2722, 53.3700]),
        ("METRO-STN-BALLYMUN", "Ballymun Metro Station", 18.0, [-6.2608, 53.3945], [-6.2592, 53.3955]),
        ("METRO-STN-AIRPORT", "Dublin Airport Terminal 1 & 2 Station", 23.5, [-6.2380, 53.4280], [-6.2360, 53.4290]),
        ("METRO-STN-SWORDS", "Swords Central Station", 15.0, [-6.2220, 53.4575], [-6.2200, 53.4585])
    ]
    for sid, sname, sdepth, (sw_lon, sw_lat), (ne_lon, ne_lat) in stn_specs:
        box_coords = [
            [sw_lon, sw_lat], [ne_lon, sw_lat],
            [ne_lon, ne_lat], [sw_lon, ne_lat],
            [sw_lon, sw_lat]
        ]
        add_station_box(sid, sname, sdepth, "#fda4af", box_coords)
        # Station surface access portal node
        add_manhole(f"{sid}-PORTAL", f"{sname} Surface Concourse Portal", "metro_underground",
                    "TII MetroLink", 6000, 14.0, "#a855f7", [(sw_lon+ne_lon)/2, (sw_lat+ne_lat)/2])

    # =========================================================================
    # 3. IRISH WATER TRANSMISSION AQUEDUCTS (Whole County Dublin Network)
    # =========================================================================
    # A. Vartry Coastal Aqueduct (Stillorgan -> Blackrock -> Ballsbridge -> Docklands)
    wtr_vartry = [
        [-6.1950, 53.2750],  # Stillorgan Reservoir Complex
        [-6.1850, 53.2880],  # Mount Merrion / Foxrock Branch
        [-6.1800, 53.3010],  # Blackrock Cross
        [-6.2050, 53.3150],  # Booterstown / Merrion Gates
        [-6.2250, 53.3280],  # Ballsbridge / RDS Corridor
        [-6.2380, 53.3420],  # Grand Canal Dock
        [-6.2320, 53.3480]   # North Wall Quay Siphon
    ]
    add_pipe("WTR-VARTRY-SPINE", "Vartry Regional Water Aqueduct (Stillorgan to Docklands)", "Vartry Aqueduct", "water_supply",
             "Uisce Éireann / Irish Water", 1600, 4.8, "Bitumen-Lined Ductile Iron Pipe",
             "Potable Bulk Transmission - Pressure 8.5 Bar", "#00e5ff", wtr_vartry,
             {"flow_capacity": "180 ML/Day", "operating_pressure": "8.5 Bar (850 kPa)"})

    # B. Poulaphouca / Ballymore Eustace Western Pipeline (Saggart -> Tallaght -> Clondalkin -> Crumlin -> City)
    wtr_poul = [
        [-6.4450, 53.2850],  # Saggart Citywest Offtake
        [-6.3750, 53.2920],  # Tallaght Cookstown Trunk
        [-6.3950, 53.3250],  # Clondalkin / Monastery Rd
        [-6.3450, 53.3310],  # Ballymount Industrial Hub
        [-6.3150, 53.3320],  # Crumlin / Dolphin's Barn
        [-6.2750, 53.3410],  # Christchurch / Dame St
        [-6.2580, 53.3480]   # Custom House Quay
    ]
    add_pipe("WTR-POUL-WEST", "Ballymore Eustace Bulk Transmission Main (Tallaght to Dublin Centre)", "Poulaphouca Trunk", "water_supply",
             "Uisce Éireann / Irish Water", 1800, 5.5, "Continuously Welded Cement-Lined Steel",
             "Strategic Southern Potable Main - Pressure 9.2 Bar", "#00e5ff", wtr_poul,
             {"flow_capacity": "240 ML/Day", "operating_pressure": "9.2 Bar (920 kPa)"})

    # C. Leixlip Northern Aqueduct (Leixlip WTW -> Lucan -> Palmerstown -> Phoenix Park -> Cabra)
    wtr_leixlip = [
        [-6.4750, 53.3550],  # Leixlip Border
        [-6.4420, 53.3560],  # Lucan Bypass / Liffey Valley
        [-6.3720, 53.3540],  # Palmerstown
        [-6.3410, 53.3550],  # Chapelizod Siphon
        [-6.3150, 53.3600],  # Phoenix Park Storage Reservoirs
        [-6.2850, 53.3650],  # Cabra / North Circular Rd
        [-6.2580, 53.3570]   # Parnell Square Central Header
    ]
    add_pipe("WTR-LEIXLIP-NORTH", "Leixlip Regional Water Aqueduct (Lucan to North Dublin)", "Leixlip Aqueduct", "water_supply",
             "Uisce Éireann / Irish Water", 1600, 4.2, "Ductile Iron Class K9",
             "Primary North-City Water Feeder", "#00e5ff", wtr_leixlip,
             {"flow_capacity": "210 ML/Day", "operating_pressure": "7.8 Bar (780 kPa)"})

    # D. Fingal & Airport Strategic Water Ring (Ballycoolin -> Blanchardstown -> Finglas -> Airport -> Swords)
    wtr_fingal = [
        [-6.3750, 53.4020],  # Ballycoolin Reservoir
        [-6.3550, 53.3920],  # Blanchardstown Corporate Park
        [-6.3150, 53.3980],  # Finglas North
        [-6.2650, 53.4210],  # Dublin Airport West
        [-6.2350, 53.4320],  # Dublin Airport Central Tank Farm
        [-6.2180, 53.4550]   # Swords South Water Tower
    ]
    add_pipe("WTR-FINGAL-RING", "Fingal Strategic Industrial Water Ring (Ballycoolin to Swords)", "Fingal Water Ring", "water_supply",
             "Uisce Éireann / Irish Water", 1200, 3.8, "High-Performance Polyethylene (PE100)",
             "Airport & Hi-Tech Economic Zone Water Supply", "#00e5ff", wtr_fingal,
             {"flow_capacity": "140 ML/Day", "operating_pressure": "6.5 Bar"})

    # Irish Water Sluice Chambers & High-Pressure Vaults
    wtr_manholes = [
        ("WTR-MH-STILLORGAN", "Stillorgan Reservoir Sluice Valve Complex", [-6.1950, 53.2750], 1800),
        ("WTR-MH-TALLAGHT", "Tallaght Cookstown Water Control Chamber", [-6.3750, 53.2920], 1600),
        ("WTR-MH-BALLYMOUNT", "Ballymount Pressure Reduction Vault", [-6.3450, 53.3310], 1400),
        ("WTR-MH-CRUMLIN", "Crumlin Cross Sluice Chamber", [-6.3150, 53.3320], 1400),
        ("WTR-MH-LUCAN", "Lucan Valley Primary Inflow Chamber", [-6.4420, 53.3560], 1600),
        ("WTR-MH-PHOENIX", "Phoenix Park Strategic Reservoir Gatehouse", [-6.3150, 53.3600], 1800),
        ("WTR-MH-BALLYCOOLIN", "Ballycoolin High-Elevation Storage Vault", [-6.3750, 53.4020], 1800),
        ("WTR-MH-AIRPORT", "Dublin Airport High-Volume Water Chamber", [-6.2350, 53.4320], 1200),
        ("WTR-MH-SWORDS", "Swords Regional Inflow Vault", [-6.2180, 53.4550], 1200),
        ("WTR-MH-BLACKROCK", "Blackrock Coastal Flow Control Vault", [-6.1800, 53.3010], 1400),
        ("WTR-MH-BALLSBRIDGE", "Ballsbridge Distribution Header Chamber", [-6.2250, 53.3280], 1400),
        ("WTR-MH-DOCKLANDS", "Docklands Liffey Crossing Siphon Vault", [-6.2320, 53.3480], 1600)
    ]
    for mhid, mhname, mpos, mdiam in wtr_manholes:
        add_manhole(mhid, mhname, "water_supply", "Irish Water Hydraulic Operations", mdiam, 4.0, "#00e5ff", mpos)

    # =========================================================================
    # 4. DUBLIN STRATEGIC DRAINAGE & SEWER TRUNKS (To Ringsend WWTP)
    # =========================================================================
    # A. Grand Canal Deep Drainage Trunk (Tallaght -> Crumlin -> Grand Canal -> Ringsend Outfall)
    drn_grand_canal = [
        [-6.3680, 53.2880],  # Tallaght South
        [-6.3420, 53.3150],  # Walkinstown
        [-6.2950, 53.3290],  # Harold's Cross
        [-6.2620, 53.3320],  # Portobello
        [-6.2380, 53.3410],  # Grand Canal Basin
        [-6.2080, 53.3420],  # Poolbeg Pumping Station
        [-6.1950, 53.3435]   # Ringsend Wastewater Treatment Works
    ]
    add_pipe("DRN-GRAND-CANAL", "Grand Canal Strategic Interceptor Sewer (Tallaght to Ringsend)", "Grand Canal Trunk", "drainage_trunk",
             "Dublin City Council / Irish Water", 2400, 6.8, "Sulphate-Resistant Reinforced Concrete",
             "Gravitational Combined Storm/Sewer Interceptor", "#10b981", drn_grand_canal,
             {"flow_capacity": "6,500 L/s", "operating_pressure": "Gravity Flow (0.25% Incline)"})

    # B. River Poddle Subterranean Culvert & Storm Relief Tunnel (Tymon Park -> Dublin Castle -> Liffey)
    drn_poddle = [
        [-6.3350, 53.3050],  # Tymon Park Flood Alleviation
        [-6.3050, 53.3210],  # Kimmage Road Lower
        [-6.2820, 53.3330],  # Harold's Cross Poddle Split
        [-6.2680, 53.3400],  # Patrick Street / St. Patrick's Cathedral Underpass
        [-6.2670, 53.3430],  # Dublin Castle Subterranean Crypt & Powder Tower
        [-6.2640, 53.3458]   # Wellington Quay Liffey Outfall
    ]
    add_pipe("DRN-PODDLE-CULVERT", "River Poddle Subterranean Flood Alleviation & Culvert", "Poddle Storm Tunnel", "drainage_trunk",
             "Dublin City Council Drainage Division", 1800, 5.2, "Segmental Concrete with Cast-Iron Liners",
             "Historic Under-City River Siphon & Storm Conduit", "#10b981", drn_poddle,
             {"flow_capacity": "4,200 L/s", "operating_pressure": "Atmospheric Flood Relief"})

    # C. North Fringe Strategic Sewer Interceptor (Howth / Baldoyle -> Raheny -> Clontarf -> Ringsend)
    drn_north_fringe = [
        [-6.0750, 53.3850],  # Howth Peninsula Drainage Catchment
        [-6.1320, 53.3950],  # Sutton / Baldoyle Interceptor
        [-6.1750, 53.3850],  # Donaghmede / Kilbarrack
        [-6.1950, 53.3720],  # Raheny
        [-6.2150, 53.3610],  # Clontarf Promenade Deep Siphon
        [-6.2080, 53.3480],  # East Link Liffey Sub-Bed Siphon
        [-6.1950, 53.3435]   # Ringsend WWTP Terminal Basin
    ]
    add_pipe("DRN-NORTH-FRINGE", "North Fringe Strategic Coastal Drainage Siphon", "North Fringe Trunk", "drainage_trunk",
             "Irish Water / Fingal County Council", 2200, 7.5, "Corrosion-Resistant Polymer Concrete",
             "Primary North Coast Sanitary Trunk to Ringsend", "#10b981", drn_north_fringe,
             {"flow_capacity": "5,800 L/s", "operating_pressure": "Gravity Inverted Siphon"})

    # D. Dodder Valley Drainage Interceptor (Tallaght -> Templeogue -> Milltown -> Donnybrook -> Ringsend)
    drn_dodder = [
        [-6.3450, 53.2820],  # Firhouse / Oldbawn
        [-6.3050, 53.2980],  # Templeogue Bridge
        [-6.2620, 53.3120],  # Milltown / Dartry
        [-6.2320, 53.3210],  # Donnybrook / Herbert Park
        [-6.2180, 53.3350],  # Irishtown / Pembroke
        [-6.1950, 53.3435]   # Ringsend WWTP
    ]
    add_pipe("DRN-DODDER-VALLEY", "Dodder Valley Regional Sewer Interceptor", "Dodder Drainage Trunk", "drainage_trunk",
             "Dún Laoghaire-Rathdown & Dublin City Council", 1800, 5.8, "Precast Reinforced Concrete",
             "Southern Valley Drainage Trunk", "#10b981", drn_dodder,
             {"flow_capacity": "4,100 L/s", "operating_pressure": "Gravity Flow"})

    # Strategic Drainage Manholes & Pumping Stations
    drn_manholes = [
        ("DRN-MH-RINGSEND", "Ringsend WWTP Primary Inlet Works Chamber", [-6.1950, 53.3435], 3200),
        ("DRN-MH-POOLBEG", "Poolbeg Major Lift Pumping Station", [-6.2080, 53.3420], 2800),
        ("DRN-MH-EASTLINK", "East-Link River Liffey Deep Sub-Bed Siphon Chamber", [-6.2080, 53.3480], 2400),
        ("DRN-MH-PORTOBELLO", "Portobello Canal Lock Storm Chamber", [-6.2620, 53.3320], 2000),
        ("DRN-MH-CASTLE", "Dublin Castle Poddle Historic Crypt Siphon", [-6.2670, 53.3430], 1800),
        ("DRN-MH-CLONTARF", "Clontarf Promenade Marine Relief Chamber", [-6.2150, 53.3610], 2200),
        ("DRN-MH-SUTTON", "Sutton Cross Drainage Inspection Vault", [-6.1320, 53.3950], 1800),
        ("DRN-MH-HOWTH", "Howth Harbour Catchment Terminal Chamber", [-6.0750, 53.3850], 1600),
        ("DRN-MH-DONNYBROOK", "Donnybrook Flood Relief Chamber", [-6.2320, 53.3210], 1800),
        ("DRN-MH-TEMPLEOGUE", "Templeogue Dodder Weir Siphon Chamber", [-6.3050, 53.2980], 1600)
    ]
    for mhid, mhname, mpos, mdiam in drn_manholes:
        add_manhole(mhid, mhname, "drainage_trunk", "DCC Drainage Operations", mdiam, 6.0, "#10b981", mpos)

    # =========================================================================
    # 5. ESB NETWORKS HIGH-VOLTAGE TRANSMISSION (220kV / 110kV Underground Grid)
    # =========================================================================
    # A. Poolbeg -> Dublin Port Tunnel -> Finglas 220kV Arterial Cable
    pwr_poolbeg_finglas = [
        [-6.1880, 53.3420],  # Poolbeg Power Station
        [-6.2180, 53.3480],  # Ringsend 220kV GIS Substation
        [-6.2250, 53.3512],  # Dublin Port Power Tunnel Siphon
        [-6.2340, 53.3720],  # Drumcondra Feeder Duct
        [-6.2750, 53.3910],  # Glasnevin Substation
        [-6.3120, 53.3990]   # Finglas 220kV Bulk Supply Substation
    ]
    add_pipe("ESB-220KV-NORTH", "ESB Networks 220kV Strategic Arterial (Poolbeg to Finglas Grid)", "ESB 220kV Ring", "power_esb",
             "ESB Networks DAC", 1100, 2.8, "Cross-Linked Polyethylene (XLPE) in Concrete Encased Duct Bank",
             "Bulk Critical Power Transmission - Voltage 220,000V", "#ef4444", pwr_poolbeg_finglas,
             {"voltage": "220,000 V (220 kV AC)", "operating_pressure": "Oil/Gas Monitored Joint Chambers"})

    # B. Inchicore 220kV -> Bluebell -> Ballymount -> Carrickmines (South Dublin)
    pwr_inchicore_carrickmines = [
        [-6.3250, 53.3410],  # Inchicore 220kV Substation
        [-6.3450, 53.3320],  # Bluebell / Grand Canal
        [-6.3550, 53.3150],  # Ballymount Power Corridor
        [-6.3150, 53.2850],  # Tallaght East 110kV Substation
        [-6.2450, 53.2750],  # Sandyford Industrial Substation (Tech Data Centres)
        [-6.1950, 53.2550]   # Carrickmines 220kV Regional Substation
    ]
    add_pipe("ESB-220KV-SOUTH", "ESB Networks 220kV Southern Transmission (Inchicore to Carrickmines)", "ESB South Grid", "power_esb",
             "ESB Networks DAC", 1100, 2.6, "Direct-Buried XLPE Underground Copper Cables",
             "Critical Tech & Data Centre Grid Feeder", "#ef4444", pwr_inchicore_carrickmines,
             {"voltage": "220,000 V (220 kV AC)", "flow_capacity": "650 MVA Capacity"})

    # C. Dublin Airport & Swords High-Reliability Feeder
    pwr_airport = [
        [-6.3120, 53.3990],  # Finglas 220kV
        [-6.2850, 53.4150],  # Dardistown / Airport South
        [-6.2420, 53.4280],  # Dublin Airport Primary 110kV Substation
        [-6.2250, 53.4480]   # Swords Business Campus Substation
    ]
    add_pipe("ESB-110KV-AIRPORT", "Dublin Airport High-Reliability Dual-Feed Power Ring", "Airport 110kV Grid", "power_esb",
             "ESB Networks DAC", 850, 2.2, "Concrete Duct Bank with Heat-Dissipation Sand Backfill",
             "Aviation Redundant Dual-Circuit Power Link", "#ef4444", pwr_airport,
             {"voltage": "110,000 V (110 kV AC)", "flow_capacity": "320 MVA"})

    # ESB High-Voltage Substations & Underground Vaults
    esb_manholes = [
        ("ESB-MH-POOLBEG", "Poolbeg Generating Station 220kV Switchgear Vault", [-6.1880, 53.3420], 1800),
        ("ESB-MH-RINGSEND", "Ringsend 220kV GIS Substation Underground Vault", [-6.2180, 53.3480], 1600),
        ("ESB-MH-FINGLAS", "Finglas 220kV Regional Transmission Hub", [-6.3120, 53.3990], 1800),
        ("ESB-MH-INCHICORE", "Inchicore 220kV Main Terminal Substation", [-6.3250, 53.3410], 1800),
        ("ESB-MH-CARRICKMINES", "Carrickmines 220kV High-Voltage Terminal Vault", [-6.1950, 53.2550], 1800),
        ("ESB-MH-SANDYFORD", "Sandyford Industrial Substation (Tech Campus Feeder)", [-6.2450, 53.2750], 1400),
        ("ESB-MH-AIRPORT", "Dublin Airport 110kV Primary Aviation Vault", [-6.2420, 53.4280], 1400),
        ("ESB-MH-TALLAGHT", "Tallaght Regional 110kV Substation Vault", [-6.3150, 53.2850], 1400)
    ]
    for mhid, mhname, mpos, mdiam in esb_manholes:
        add_manhole(mhid, mhname, "power_esb", "ESB Networks High Voltage", mdiam, 2.5, "#ef4444", mpos)

    # =========================================================================
    # 6. GAS NETWORKS IRELAND (High-Pressure Transmission Pipelines)
    # =========================================================================
    # A. Brownsbarn to Citywest & Sandyford Pipeline
    gas_south = [
        [-6.4420, 53.2910],  # Brownsbarn Offtake Station
        [-6.3950, 53.2880],  # Citywest Strategic Gas Tap
        [-6.3450, 53.2810],  # Tallaght South Bypass
        [-6.2850, 53.2720],  # Dundrum / Stepaside Offtake
        [-6.2350, 53.2680]   # Sandyford Gas Regulation Station
    ]
    add_pipe("GNI-HP-SOUTH", "Gas Networks Ireland High-Pressure Feeder (Brownsbarn to Sandyford)", "GNI South High-Pressure", "gas_gni",
             "Gas Networks Ireland (GNI)", 600, 2.4, "Epoxy-Coated Seamless Steel with Cathodic Protection",
             "High-Pressure Natural Gas Grid - Pressure 19 Bar", "#f97316", gas_south,
             {"operating_pressure": "19 Bar (1.9 MPa)", "flow_capacity": "120,000 m³/Hour"})

    # B. Abbotstown to Dublin Airport & Port Gas Line
    gas_north = [
        [-6.3650, 53.3950],  # Abbotstown Offtake
        [-6.3150, 53.4020],  # Finglas North Pressure Reduction Station
        [-6.2550, 53.4180],  # Dublin Airport Cogeneration Plant
        [-6.2180, 53.3850],  # Whitehall East
        [-6.2050, 53.3550],  # North Wall Power Station
        [-6.1880, 53.3420]   # Poolbeg CCGT Gas Turbine Facility
    ]
    add_pipe("GNI-HP-NORTH", "GNI Strategic Power Plant Gas Main (Abbotstown to Poolbeg CCGT)", "GNI North Transmission", "gas_gni",
             "Gas Networks Ireland (GNI)", 750, 2.8, "X65 High-Tensile Steel with Fusion-Bonded Epoxy",
             "Thermal Power & Cogeneration High-Pressure Main", "#f97316", gas_north,
             {"operating_pressure": "40 Bar (4.0 MPa)", "flow_capacity": "280,000 m³/Hour"})

    # GNI Pressure Reduction Stations & Valve Vaults
    gni_manholes = [
        ("GNI-MH-BROWNSBARN", "Brownsbarn High-Pressure Offtake & Odorization Hub", [-6.4420, 53.2910], 1200),
        ("GNI-MH-SANDYFORD", "Sandyford Above-Ground Regulation Station (AGI) Vault", [-6.2350, 53.2680], 1000),
        ("GNI-MH-ABBOTSTOWN", "Abbotstown National Grid Transmission Tap Vault", [-6.3650, 53.3950], 1200),
        ("GNI-MH-AIRPORT", "Dublin Airport Cogeneration Pressure Control Station", [-6.2550, 53.4180], 1000),
        ("GNI-MH-POOLBEG", "Poolbeg CCGT Power Plant Gas Regulation Terminal", [-6.1880, 53.3420], 1400)
    ]
    for mhid, mhname, mpos, mdiam in gni_manholes:
        add_manhole(mhid, mhname, "gas_gni", "Gas Networks Ireland Transmission", mdiam, 2.2, "#f97316", mpos)

    # =========================================================================
    # 7. DCC TELECOM & FIBRE OPTIC STRATEGIC BACKBONE (Silicon Docks / Centre)
    # =========================================================================
    telecom_routes = [
        ("DCC-TEL-DOCKLANDS", "Dublin Docklands Silicon Docks Optical Fiber Spine", [
            [-6.2520, 53.3480], [-6.2420, 53.3475], [-6.2320, 53.3460],
            [-6.2250, 53.3440], [-6.2180, 53.3420]
        ], "#eab308"),
        ("DCC-TEL-CITY-AXIS", "Dublin City Hall to Heuston Station Municipal Fiber Duct", [
            [-6.2580, 53.3440], [-6.2680, 53.3435], [-6.2780, 53.3440],
            [-6.2880, 53.3450], [-6.2950, 53.3465]
        ], "#eab308"),
        ("DCC-TEL-BALLSBRIDGE", "Ballsbridge to IFSC High-Speed Finance Data Highway", [
            [-6.2250, 53.3280], [-6.2350, 53.3360], [-6.2450, 53.3440], [-6.2480, 53.3500]
        ], "#eab308")
    ]
    for tid, tname, tcoords, tcol in telecom_routes:
        add_pipe(tid, tname, tname, "telecom", "Dublin City Council Digital Infrastructure", 300, 1.2,
                 "Multi-Duct Bundled HDPE Sub-Ducts with 432-Core Single-Mode Fiber",
                 "Ultra-High Density Municipal Broadband Duct", tcol, tcoords,
                 {"operating_pressure": "Pressurized Dry Air Purged", "flow_capacity": "432 Core Dark Fiber Pairs"})
        add_manhole(f"{tid}-VAULT", f"{tname} Optical Splice Chamber", "telecom",
                    "DCC Telecom Operations", 800, 1.4, tcol, tcoords[len(tcoords)//2])

    # =========================================================================
    # 8. SERVICE LATERALS CONNECTING PROMINENT DUBLIN LANDMARKS (Dashed Lines)
    # =========================================================================
    landmarks = [
        ("Custom House (State Revenue HQ)", [-6.2536, 53.3486], [-6.2536, 53.3465], "water_supply", "water", "#00e5ff", 250),
        ("Convention Centre Dublin (CCD)", [-6.2415, 53.3478], [-6.2415, 53.3465], "power_esb", "power", "#ef4444", 400),
        ("Central Bank of Ireland (North Wall)", [-6.2325, 53.3482], [-6.2325, 53.3465], "telecom", "telecom", "#eab308", 200),
        ("Aviva Stadium (Lansdowne Road)", [-6.2285, 53.3352], [-6.2250, 53.3280], "water_supply", "water", "#00e5ff", 350),
        ("RDS Arena (Ballsbridge)", [-6.2275, 53.3265], [-6.2250, 53.3280], "drainage_trunk", "drainage", "#10b981", 400),
        ("St. Stephen's Green Shopping Centre", [-6.2618, 53.3398], [-6.2605, 53.3385], "metro_underground", "metro", "#a855f7", 500),
        ("Trinity College Dublin (Science Gallery)", [-6.2540, 53.3435], [-6.2575, 53.3465], "telecom", "telecom", "#eab308", 150),
        ("The Spire / GPO (O'Connell Street)", [-6.2602, 53.3498], [-6.2600, 53.3525], "metro_underground", "metro", "#a855f7", 400),
        ("Mater Misericordiae University Hospital", [-6.2660, 53.3585], [-6.2645, 53.3595], "water_supply", "water", "#00e5ff", 300),
        ("Croke Park Stadium (GAA Headquarters)", [-6.2515, 53.3605], [-6.2340, 53.3720], "power_esb", "power", "#ef4444", 500),
        ("Dublin Airport Terminal 1", [-6.2385, 53.4295], [-6.2370, 53.4285], "metro_underground", "metro", "#a855f7", 600),
        ("Dublin Airport Terminal 2", [-6.2355, 53.4275], [-6.2370, 53.4285], "water_supply", "water", "#00e5ff", 400),
        ("The Square Tallaght Shopping Centre", [-6.3710, 53.2865], [-6.3750, 53.2920], "gas_gni", "gas", "#f97316", 250),
        ("Dundrum Town Centre", [-6.2425, 53.2875], [-6.2450, 53.2750], "power_esb", "power", "#ef4444", 450),
        ("Microsoft & Vodafone Campus (Sandyford)", [-6.2160, 53.2760], [-6.2350, 53.2680], "telecom", "telecom", "#eab308", 200),
        ("Liffey Valley Shopping Centre (Lucan)", [-6.3980, 53.3525], [-6.4420, 53.3560], "water_supply", "water", "#00e5ff", 300),
        ("Blanchardstown Centre (West Dublin)", [-6.3910, 53.3920], [-6.3550, 53.3920], "power_esb", "power", "#ef4444", 450),
        ("Dún Laoghaire Ferry Terminal & Harbour", [-6.1340, 53.2960], [-6.1800, 53.3010], "water_supply", "water", "#00e5ff", 300)
    ]
    for idx, (bname, bpos, pipe_pos, ccat, ctype, col, diam) in enumerate(landmarks):
        add_lateral(f"LAT-{idx+1:04d}", f"{bname} Direct Service Connection", bname, ccat,
                    "Irish Statutory Utility Operations", diam, 2.1, col, [bpos, pipe_pos])

    return {
        "type": "FeatureCollection",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": features
    }

if __name__ == "__main__":
    data = create_features()
    with open(UTILITIES_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Generated {len(data['features'])} Whole Dublin Subterranean Utilities covering all Greater Dublin regions!")
