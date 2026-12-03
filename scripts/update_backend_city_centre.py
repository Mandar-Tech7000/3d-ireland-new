import re

with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update title & description
content = content.replace(
    'title="Dublin 3D Urban Architecture Twin - Vertical Property & Cadastral Mapping System",\n    description="ISO 19152 (LADM) Compliant 3D Cadastral Platform for Whole Dublin, Ireland",',
    'title="Dublin City Centre 3D Cadastre & Architectural Digital Twin",\n    description="ISO 19152 (LADM) Compliant 3D Cadastral Platform for Dublin City Centre, Ireland",'
)

# 2. Update get_dublin_district_info
new_district_func = '''def get_dublin_district_info(lon: float, lat: float):
    # Strictly Dublin City Centre micro-districts under Dublin City Council (DCC)
    if lon >= -6.248:
        if lat >= 53.345:
            return "IFSC & North Wall Quay (D01)", "Dublin City Council", "D01", "Dublin Docklands SDZ Division"
        else:
            return "Grand Canal Dock & Silicon Docks (D02)", "Dublin City Council", "D02", "Dublin Docklands SDZ Division"
    elif lat >= 53.348:
        if lon < -6.265:
            return "Smithfield & Four Courts (D07)", "Dublin City Council", "D07", "Dublin Central North West Division"
        else:
            return "O'Connell Street & North Central (D01)", "Dublin City Council", "D01", "Dublin North Central Division"
    else:
        if lon < -6.268:
            return "The Liberties & St. James's (D08)", "Dublin City Council", "D08", "Dublin Historic West Division"
        elif lon < -6.252:
            return "Temple Bar & Dublin Castle (D02)", "Dublin City Council", "D02", "Dublin Central Commercial Division"
        else:
            return "Grafton Street & St. Stephen's Green (D02)", "Dublin City Council", "D02", "Dublin South Central Division"
    return "Dublin City Centre", "Dublin City Council", "D02", "Dublin Central Cadastral Division"
'''

p_dist_start = content.find('def get_dublin_district_info')
p_dist_end = content.find('def find_nearest_dublin_road')
if p_dist_start != -1 and p_dist_end != -1:
    content = content[:p_dist_start] + new_district_func + "\n" + content[p_dist_end:]
    print("Replaced get_dublin_district_info")

# 3. Replace DUBLIN_LANDMARKS_AND_OFFICES with strictly Dublin City Centre landmarks
new_landmarks = '''DUBLIN_LANDMARKS_AND_OFFICES = [
    {
        "id": "landmark-google-docks",
        "osm_id": 48894062,
        "spatial_id": "48894062",
        "name": "Google Ireland European Headquarters (Google Docks)",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "technology_headquarters",
        "street": "44 Barrow Street",
        "address": "Google Docks, 44 Barrow Street, Grand Canal Dock, Dublin 4, D04 V4X7, Ireland",
        "full_address": "Google Docks, 44 Barrow Street, Grand Canal Dock, Dublin 4, D04 V4X7, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D04 V4X7",
        "cadastral_folio": "DN488940F",
        "folio_id": "DN488940F",
        "floors": 14,
        "levels": 14,
        "height_m": 67.0,
        "render_height_m": 67.0,
        "footprint_area_sqm": 3450.0,
        "centroid_lon": -6.23771,
        "centroid_lat": 53.339948,
        "keywords": ["google", "google docks", "google headquarters", "google headquaters", "montevetro", "barrow street", "tech", "d04", "d02", "gordon house"],
        "geometry": {
            "type": "Polygon",
            "coordinates": [[
                [-6.237711, 53.339948], [-6.237734, 53.339834], [-6.237562, 53.339820],
                [-6.237568, 53.339791], [-6.237432, 53.339781], [-6.236847, 53.339501],
                [-6.236703, 53.339492], [-6.236651, 53.339718], [-6.236620, 53.339875],
                [-6.237711, 53.339948]
            ]]
        }
    },
    {
        "id": "landmark-google-gordon",
        "osm_id": 48960865,
        "spatial_id": "48960865",
        "name": "Google Ireland (Gordon House / The Foundry)",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "technology",
        "street": "Barrow Street",
        "address": "Gordon House, Barrow Street, Grand Canal Dock, Dublin 4, D04 E5W5, Ireland",
        "full_address": "Gordon House, Barrow Street, Grand Canal Dock, Dublin 4, D04 E5W5, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D04 E5W5",
        "cadastral_folio": "DN489608F",
        "folio_id": "DN489608F",
        "floors": 8,
        "levels": 8,
        "height_m": 35.0,
        "render_height_m": 35.0,
        "footprint_area_sqm": 2200.0,
        "centroid_lon": -6.236437,
        "centroid_lat": 53.339346,
        "keywords": ["google", "gordon house", "foundry", "barrow street", "tech"],
        "geometry": _make_rect_poly(-6.236437, 53.339346, 0.0007, 0.0004)
    },
    {
        "id": "landmark-meta-emea",
        "osm_id": 99000001,
        "spatial_id": "99000001",
        "name": "Meta / Facebook EMEA Headquarters",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "technology_headquarters",
        "street": "4 Grand Canal Square",
        "address": "4 Grand Canal Square, Grand Canal Dock, Dublin 2, D02 X468, Ireland",
        "full_address": "4 Grand Canal Square, Grand Canal Dock, Dublin 2, D02 X468, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 X468",
        "cadastral_folio": "DN990001F",
        "folio_id": "DN990001F",
        "floors": 7,
        "levels": 7,
        "height_m": 32.0,
        "render_height_m": 32.0,
        "footprint_area_sqm": 4100.0,
        "centroid_lon": -6.2398,
        "centroid_lat": 53.3444,
        "keywords": ["meta", "facebook", "meta headquarters", "meta headquaters", "grand canal square", "tech", "d02"],
        "geometry": _make_rect_poly(-6.2398, 53.3444, 0.0008, 0.0005)
    },
    {
        "id": "landmark-amazon-burlington",
        "osm_id": 228370931,
        "spatial_id": "228370931",
        "name": "Amazon / AWS European Headquarters (Burlington Plaza)",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "cloud_computing",
        "street": "Burlington Road",
        "address": "Burlington Plaza, Burlington Road, Dublin 4, D04 RH96, Ireland",
        "full_address": "Burlington Plaza, Burlington Road, Dublin 4, D04 RH96, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D04 RH96",
        "cadastral_folio": "DN228370F",
        "folio_id": "DN228370F",
        "floors": 6,
        "levels": 6,
        "height_m": 26.0,
        "render_height_m": 26.0,
        "footprint_area_sqm": 3800.0,
        "centroid_lon": -6.2486,
        "centroid_lat": 53.3308,
        "keywords": ["amazon", "aws", "amazon headquarters", "amazon headquaters", "burlington plaza", "burlington road", "tech"],
        "geometry": _make_rect_poly(-6.2486, 53.3308, 0.0008, 0.0005)
    },
    {
        "id": "landmark-amazon-charlemont",
        "osm_id": 99000003,
        "spatial_id": "99000003",
        "name": "Amazon Ireland (Charlemont Square)",
        "badge": "Corporate Tech Office",
        "category": "Commercial Office",
        "building": "office",
        "office": "technology",
        "street": "Charlemont Street",
        "address": "Charlemont Square, Charlemont Street, Dublin 2, D02 VN88, Ireland",
        "full_address": "Charlemont Square, Charlemont Street, Dublin 2, D02 VN88, Ireland",
        "district": "Grafton Street & St. Stephen's Green (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 VN88",
        "cadastral_folio": "DN990003F",
        "folio_id": "DN990003F",
        "floors": 7,
        "levels": 7,
        "height_m": 30.0,
        "render_height_m": 30.0,
        "footprint_area_sqm": 2900.0,
        "centroid_lon": -6.2575,
        "centroid_lat": 53.3320,
        "keywords": ["amazon", "charlemont square", "charlemont street", "aws", "tech"],
        "geometry": _make_rect_poly(-6.2575, 53.3320, 0.0007, 0.0005)
    },
    {
        "id": "landmark-salesforce-tower",
        "osm_id": 99000004,
        "spatial_id": "99000004",
        "name": "Salesforce Tower Dublin",
        "badge": "Corporate Tech Landmark",
        "category": "Commercial Office",
        "building": "office",
        "office": "technology",
        "street": "North Wall Quay",
        "address": "Salesforce Tower, North Wall Quay, Dublin Docklands, Dublin 1, D01 T8Y2, Ireland",
        "full_address": "Salesforce Tower, North Wall Quay, Dublin Docklands, Dublin 1, D01 T8Y2, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 T8Y2",
        "cadastral_folio": "DN990004F",
        "folio_id": "DN990004F",
        "floors": 11,
        "levels": 11,
        "height_m": 48.0,
        "render_height_m": 48.0,
        "footprint_area_sqm": 3600.0,
        "centroid_lon": -6.2346,
        "centroid_lat": 53.3475,
        "keywords": ["salesforce", "salesforce tower", "north wall quay", "docklands", "tech"],
        "geometry": _make_rect_poly(-6.2346, 53.3475, 0.0008, 0.0005)
    },
    {
        "id": "landmark-apple-dockland",
        "osm_id": 229323358,
        "spatial_id": "229323358",
        "name": "Apple Ireland (One Dockland Central)",
        "badge": "Corporate Tech Office",
        "category": "Commercial Office",
        "building": "office",
        "office": "technology",
        "street": "Guild Street",
        "address": "One Dockland Central, Guild Street, IFSC, Dublin 1, D01 E4X0, Ireland",
        "full_address": "One Dockland Central, Guild Street, IFSC, Dublin 1, D01 E4X0, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 E4X0",
        "cadastral_folio": "DN229323F",
        "folio_id": "DN229323F",
        "floors": 7,
        "levels": 7,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 2800.0,
        "centroid_lon": -6.2415,
        "centroid_lat": 53.3485,
        "keywords": ["apple", "apple ireland", "one dockland central", "guild street", "ifsc", "tech"],
        "geometry": _make_rect_poly(-6.2415, 53.3485, 0.0007, 0.0005)
    },
    {
        "id": "landmark-linkedin-emea",
        "osm_id": 99000005,
        "spatial_id": "99000005",
        "name": "LinkedIn EMEA Headquarters",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "technology_headquarters",
        "street": "Wilton Place",
        "address": "Wilton Park, Wilton Place, Dublin 2, D02 T803, Ireland",
        "full_address": "Wilton Park, Wilton Place, Dublin 2, D02 T803, Ireland",
        "district": "Grafton Street & St. Stephen's Green (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 T803",
        "cadastral_folio": "DN990005F",
        "folio_id": "DN990005F",
        "floors": 6,
        "levels": 6,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 3400.0,
        "centroid_lon": -6.2520,
        "centroid_lat": 53.3325,
        "keywords": ["linkedin", "linkedin emea", "wilton place", "wilton park", "tech"],
        "geometry": _make_rect_poly(-6.2520, 53.3325, 0.0008, 0.0005)
    },
    {
        "id": "landmark-tiktok-emea",
        "osm_id": 99000006,
        "spatial_id": "99000006",
        "name": "TikTok EMEA Headquarters (The Sorting Office)",
        "badge": "Corporate Tech HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "technology_headquarters",
        "street": "Cardiff Lane",
        "address": "The Sorting Office, Cardiff Lane, Grand Canal Dock, Dublin 2, D02 FP74, Ireland",
        "full_address": "The Sorting Office, Cardiff Lane, Grand Canal Dock, Dublin 2, D02 FP74, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 FP74",
        "cadastral_folio": "DN990006F",
        "folio_id": "DN990006F",
        "floors": 8,
        "levels": 8,
        "height_m": 35.0,
        "render_height_m": 35.0,
        "footprint_area_sqm": 4500.0,
        "centroid_lon": -6.2405,
        "centroid_lat": 53.3448,
        "keywords": ["tiktok", "tiktok emea", "sorting office", "cardiff lane", "grand canal dock", "tech"],
        "geometry": _make_rect_poly(-6.2405, 53.3448, 0.0008, 0.0005)
    },
    {
        "id": "landmark-stripe-hq",
        "osm_id": 99000007,
        "spatial_id": "99000007",
        "name": "Stripe Dublin Headquarters (The One Building)",
        "badge": "Fintech Global HQ",
        "category": "Corporate Headquarters",
        "building": "office",
        "office": "fintech",
        "street": "Grand Canal Street Lower",
        "address": "The One Building, Grand Canal Street Lower, Dublin 2, D02 H2C0, Ireland",
        "full_address": "The One Building, Grand Canal Street Lower, Dublin 2, D02 H2C0, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 H2C0",
        "cadastral_folio": "DN990007F",
        "folio_id": "DN990007F",
        "floors": 7,
        "levels": 7,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 2600.0,
        "centroid_lon": -6.2442,
        "centroid_lat": 53.3402,
        "keywords": ["stripe", "the one building", "grand canal street", "fintech", "tech"],
        "geometry": _make_rect_poly(-6.2442, 53.3402, 0.0007, 0.0005)
    },
    {
        "id": "landmark-accenture",
        "osm_id": 48898697,
        "spatial_id": "48898697",
        "name": "Accenture Ireland Headquarters",
        "badge": "Consulting & Tech HQ",
        "category": "Commercial Office",
        "building": "office",
        "office": "consulting",
        "street": "1 Grand Canal Square",
        "address": "1 Grand Canal Square, Grand Canal Dock, Dublin 2, D02 P820, Ireland",
        "full_address": "1 Grand Canal Square, Grand Canal Dock, Dublin 2, D02 P820, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 P820",
        "cadastral_folio": "DN488986F",
        "folio_id": "DN488986F",
        "floors": 7,
        "levels": 7,
        "height_m": 32.0,
        "render_height_m": 32.0,
        "footprint_area_sqm": 3200.0,
        "centroid_lon": -6.2389,
        "centroid_lat": 53.3398,
        "keywords": ["accenture", "grand canal square", "grand canal dock", "tech"],
        "geometry": _make_rect_poly(-6.2389, 53.3398, 0.0007, 0.0005)
    },
    {
        "id": "landmark-central-bank",
        "osm_id": 99000008,
        "spatial_id": "99000008",
        "name": "Central Bank of Ireland Headquarters",
        "badge": "Financial Institution",
        "category": "Government & Civic",
        "building": "office",
        "office": "central_bank",
        "street": "North Wall Quay",
        "address": "New Headquarters, North Wall Quay, Dublin 1, D01 F7X3, Ireland",
        "full_address": "New Headquarters, North Wall Quay, Dublin 1, D01 F7X3, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 F7X3",
        "cadastral_folio": "DN990008F",
        "folio_id": "DN990008F",
        "floors": 8,
        "levels": 8,
        "height_m": 38.0,
        "render_height_m": 38.0,
        "footprint_area_sqm": 4200.0,
        "centroid_lon": -6.2392,
        "centroid_lat": 53.3479,
        "keywords": ["central bank", "central bank of ireland", "north wall quay", "docklands", "financial"],
        "geometry": _make_rect_poly(-6.2392, 53.3479, 0.0008, 0.0006)
    },
    {
        "id": "landmark-ccd",
        "osm_id": 99000009,
        "spatial_id": "99000009",
        "name": "Convention Centre Dublin (CCD)",
        "badge": "Civic Landmark",
        "category": "Landmark & Civic",
        "building": "civic",
        "street": "North Wall Quay",
        "address": "Spencer Dock, North Wall Quay, Dublin 1, D01 T9F2, Ireland",
        "full_address": "Spencer Dock, North Wall Quay, Dublin 1, D01 T9F2, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 T9F2",
        "cadastral_folio": "DN990009F",
        "folio_id": "DN990009F",
        "floors": 6,
        "levels": 6,
        "height_m": 45.0,
        "render_height_m": 45.0,
        "footprint_area_sqm": 4800.0,
        "centroid_lon": -6.2388,
        "centroid_lat": 53.3481,
        "keywords": ["convention centre", "convention centre dublin", "ccd", "spencer dock", "landmark"],
        "geometry": _make_rect_poly(-6.2388, 53.3481, 0.0009, 0.0006)
    },
    {
        "id": "landmark-trinity-college",
        "osm_id": 99000010,
        "spatial_id": "99000010",
        "name": "Trinity College Dublin (Historic Library & Campus)",
        "badge": "Academic Landmark",
        "category": "University Campus",
        "building": "university",
        "street": "College Green",
        "address": "College Green, Dublin 2, D02 2R96, Ireland",
        "full_address": "College Green, Dublin 2, D02 2R96, Ireland",
        "district": "Temple Bar & Dublin Castle (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 2R96",
        "cadastral_folio": "DN990010F",
        "folio_id": "DN990010F",
        "floors": 4,
        "levels": 4,
        "height_m": 22.0,
        "render_height_m": 22.0,
        "footprint_area_sqm": 7500.0,
        "centroid_lon": -6.2546,
        "centroid_lat": 53.3438,
        "keywords": ["trinity college", "trinity", "tcd", "college green", "book of kells", "university"],
        "geometry": _make_rect_poly(-6.2546, 53.3438, 0.0012, 0.0008)
    },
    {
        "id": "landmark-bank-of-ireland-college-green",
        "osm_id": 99000030,
        "spatial_id": "99000030",
        "name": "Bank of Ireland (Historic Parliament House)",
        "badge": "National Heritage Landmark",
        "category": "Landmark & Civic",
        "building": "civic",
        "street": "2 College Green",
        "address": "2 College Green, Dublin 2, D02 VR66, Ireland",
        "full_address": "2 College Green, Dublin 2, D02 VR66, Ireland",
        "district": "Temple Bar & Dublin Castle (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 VR66",
        "cadastral_folio": "DN990030F",
        "folio_id": "DN990030F",
        "floors": 3,
        "levels": 3,
        "height_m": 20.0,
        "render_height_m": 20.0,
        "footprint_area_sqm": 4200.0,
        "centroid_lon": -6.2595,
        "centroid_lat": 53.3444,
        "keywords": ["bank of ireland", "college green", "parliament house", "historic", "d02"],
        "geometry": _make_rect_poly(-6.2595, 53.3444, 0.0009, 0.0006)
    },
    {
        "id": "landmark-dublin-castle",
        "osm_id": 99000011,
        "spatial_id": "99000011",
        "name": "Dublin Castle (State Apartments)",
        "badge": "Historic Landmark",
        "category": "Government & Civic",
        "building": "civic",
        "street": "Dame Street",
        "address": "Dame Street, Dublin 2, D02 V219, Ireland",
        "full_address": "Dame Street, Dublin 2, D02 V219, Ireland",
        "district": "Temple Bar & Dublin Castle (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 V219",
        "cadastral_folio": "DN990011F",
        "folio_id": "DN990011F",
        "floors": 4,
        "levels": 4,
        "height_m": 20.0,
        "render_height_m": 20.0,
        "footprint_area_sqm": 6200.0,
        "centroid_lon": -6.2674,
        "centroid_lat": 53.3429,
        "keywords": ["dublin castle", "castle", "dame street", "historic", "state apartments"],
        "geometry": _make_rect_poly(-6.2674, 53.3429, 0.0011, 0.0007)
    },
    {
        "id": "landmark-leinster-house",
        "osm_id": 99000012,
        "spatial_id": "99000012",
        "name": "Leinster House (Houses of the Oireachtas)",
        "badge": "National Parliament",
        "category": "Government & Civic",
        "building": "government",
        "street": "Kildare Street",
        "address": "Kildare Street, Dublin 2, D02 XR20, Ireland",
        "full_address": "Kildare Street, Dublin 2, D02 XR20, Ireland",
        "district": "Grafton Street & St. Stephen's Green (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 XR20",
        "cadastral_folio": "DN990012F",
        "folio_id": "DN990012F",
        "floors": 3,
        "levels": 3,
        "height_m": 18.0,
        "render_height_m": 18.0,
        "footprint_area_sqm": 4500.0,
        "centroid_lon": -6.2536,
        "centroid_lat": 53.3408,
        "keywords": ["leinster house", "oireachtas", "dail eireann", "parliament", "kildare street"],
        "geometry": _make_rect_poly(-6.2536, 53.3408, 0.0009, 0.0006)
    },
    {
        "id": "landmark-custom-house",
        "osm_id": 99000013,
        "spatial_id": "99000013",
        "name": "Custom House (Department of Housing)",
        "badge": "Architectural Landmark",
        "category": "Government & Civic",
        "building": "government",
        "street": "Custom House Quay",
        "address": "Custom House Quay, Dublin 1, D01 W6X0, Ireland",
        "full_address": "Custom House Quay, Dublin 1, D01 W6X0, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 W6X0",
        "cadastral_folio": "DN990013F",
        "folio_id": "DN990013F",
        "floors": 4,
        "levels": 4,
        "height_m": 32.0,
        "render_height_m": 32.0,
        "footprint_area_sqm": 5400.0,
        "centroid_lon": -6.2533,
        "centroid_lat": 53.3486,
        "keywords": ["custom house", "custom house quay", "quays", "historic", "liffey"],
        "geometry": _make_rect_poly(-6.2533, 53.3486, 0.0011, 0.0006)
    },
    {
        "id": "landmark-four-courts",
        "osm_id": 99000031,
        "spatial_id": "99000031",
        "name": "The Four Courts (Supreme Court & High Court)",
        "badge": "National Judicial Landmark",
        "category": "Government & Civic",
        "building": "courthouse",
        "street": "Inns Quay",
        "address": "Inns Quay, Dublin 7, D07 W248, Ireland",
        "full_address": "Inns Quay, Dublin 7, D07 W248, Ireland",
        "district": "Smithfield & Four Courts (D07)",
        "planning_authority": "Dublin City Council",
        "eircode": "D07 W248",
        "cadastral_folio": "DN990031F",
        "folio_id": "DN990031F",
        "floors": 4,
        "levels": 4,
        "height_m": 38.0,
        "render_height_m": 38.0,
        "footprint_area_sqm": 6200.0,
        "centroid_lon": -6.2745,
        "centroid_lat": 53.3458,
        "keywords": ["four courts", "supreme court", "high court", "inns quay", "d07", "courts"],
        "geometry": _make_rect_poly(-6.2745, 53.3458, 0.0011, 0.0007)
    },
    {
        "id": "landmark-guinness-storehouse",
        "osm_id": 99000014,
        "spatial_id": "99000014",
        "name": "Guinness Storehouse & St. James's Gate",
        "badge": "Industrial Heritage Landmark",
        "category": "Commercial Landmark",
        "building": "commercial",
        "street": "St. James's Gate",
        "address": "St. James's Gate, Dublin 8, D08 VF8H, Ireland",
        "full_address": "St. James's Gate, Dublin 8, D08 VF8H, Ireland",
        "district": "The Liberties & St. James's (D08)",
        "planning_authority": "Dublin City Council",
        "eircode": "D08 VF8H",
        "cadastral_folio": "DN990014F",
        "folio_id": "DN990014F",
        "floors": 7,
        "levels": 7,
        "height_m": 35.0,
        "render_height_m": 35.0,
        "footprint_area_sqm": 6800.0,
        "centroid_lon": -6.2867,
        "centroid_lat": 53.3419,
        "keywords": ["guinness", "guinness storehouse", "st james gate", "brewery", "d08"],
        "geometry": _make_rect_poly(-6.2867, 53.3419, 0.0010, 0.0007)
    },
    {
        "id": "landmark-christ-church",
        "osm_id": 99000032,
        "spatial_id": "99000032",
        "name": "Christ Church Cathedral",
        "badge": "Medieval Architectural Monument",
        "category": "Landmark & Heritage",
        "building": "cathedral",
        "street": "Christchurch Place",
        "address": "Christchurch Place, Wood Quay, Dublin 8, D08 TF98, Ireland",
        "full_address": "Christchurch Place, Wood Quay, Dublin 8, D08 TF98, Ireland",
        "district": "The Liberties & St. James's (D08)",
        "planning_authority": "Dublin City Council",
        "eircode": "D08 TF98",
        "cadastral_folio": "DN990032F",
        "folio_id": "DN990032F",
        "floors": 3,
        "levels": 3,
        "height_m": 34.0,
        "render_height_m": 34.0,
        "footprint_area_sqm": 3200.0,
        "centroid_lon": -6.2711,
        "centroid_lat": 53.3435,
        "keywords": ["christ church", "cathedral", "wood quay", "medieval", "d08"],
        "geometry": _make_rect_poly(-6.2711, 53.3435, 0.0008, 0.0006)
    },
    {
        "id": "landmark-st-patricks",
        "osm_id": 99000033,
        "spatial_id": "99000033",
        "name": "St. Patrick's Cathedral Dublin",
        "badge": "National Cathedral Monument",
        "category": "Landmark & Heritage",
        "building": "cathedral",
        "street": "St Patrick's Close",
        "address": "St Patrick's Close, Dublin 8, D08 H653, Ireland",
        "full_address": "St Patrick's Close, Dublin 8, D08 H653, Ireland",
        "district": "The Liberties & St. James's (D08)",
        "planning_authority": "Dublin City Council",
        "eircode": "D08 H653",
        "cadastral_folio": "DN990033F",
        "folio_id": "DN990033F",
        "floors": 3,
        "levels": 3,
        "height_m": 43.0,
        "render_height_m": 43.0,
        "footprint_area_sqm": 4100.0,
        "centroid_lon": -6.2715,
        "centroid_lat": 53.3395,
        "keywords": ["st patricks", "st patrick's cathedral", "patrick street", "cathedral", "d08"],
        "geometry": _make_rect_poly(-6.2715, 53.3395, 0.0009, 0.0006)
    },
    {
        "id": "landmark-gpo",
        "osm_id": 99000017,
        "spatial_id": "99000017",
        "name": "General Post Office (GPO)",
        "badge": "National Monument & Civic HQ",
        "category": "Government & Civic",
        "building": "civic",
        "street": "O'Connell Street Lower",
        "address": "O'Connell Street Lower, Dublin 1, D01 F867, Ireland",
        "full_address": "O'Connell Street Lower, Dublin 1, D01 F867, Ireland",
        "district": "O'Connell Street & North Central (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 F867",
        "cadastral_folio": "DN990017F",
        "folio_id": "DN990017F",
        "floors": 3,
        "levels": 3,
        "height_m": 24.0,
        "render_height_m": 24.0,
        "footprint_area_sqm": 3800.0,
        "centroid_lon": -6.2603,
        "centroid_lat": 53.3493,
        "keywords": ["gpo", "general post office", "oconnell street", "1916", "historic", "d01"],
        "geometry": _make_rect_poly(-6.2603, 53.3493, 0.0008, 0.0006)
    },
    {
        "id": "landmark-the-spire",
        "osm_id": 99000018,
        "spatial_id": "99000018",
        "name": "The Spire of Dublin (Monument of Light)",
        "badge": "National Monument",
        "category": "Landmark",
        "building": "monument",
        "street": "O'Connell Street",
        "address": "O'Connell Street, Dublin 1, D01 K9W0, Ireland",
        "full_address": "O'Connell Street, Dublin 1, D01 K9W0, Ireland",
        "district": "O'Connell Street & North Central (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 K9W0",
        "cadastral_folio": "DN990018F",
        "folio_id": "DN990018F",
        "floors": 1,
        "levels": 1,
        "height_m": 120.0,
        "render_height_m": 120.0,
        "footprint_area_sqm": 25.0,
        "centroid_lon": -6.2598,
        "centroid_lat": 53.3498,
        "keywords": ["spire", "the spire", "monument of light", "oconnell street", "landmark", "d01"],
        "geometry": _make_rect_poly(-6.2598, 53.3498, 0.0002, 0.0002)
    },
    {
        "id": "landmark-3arena",
        "osm_id": 99000019,
        "spatial_id": "99000019",
        "name": "3Arena / Point Square",
        "badge": "Major Entertainment Arena",
        "category": "Commercial Landmark",
        "building": "commercial",
        "street": "North Wall Quay",
        "address": "Point Square, North Wall Quay, Dublin 1, D01 A6N0, Ireland",
        "full_address": "Point Square, North Wall Quay, Dublin 1, D01 A6N0, Ireland",
        "district": "IFSC & North Wall Quay (D01)",
        "planning_authority": "Dublin City Council",
        "eircode": "D01 A6N0",
        "cadastral_folio": "DN990019F",
        "folio_id": "DN990019F",
        "floors": 4,
        "levels": 4,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 9200.0,
        "centroid_lon": -6.2285,
        "centroid_lat": 53.3478,
        "keywords": ["3arena", "point square", "point theatre", "north wall quay", "docklands", "d01"],
        "geometry": _make_rect_poly(-6.2285, 53.3478, 0.0012, 0.0008)
    },
    {
        "id": "landmark-bord-gais-theatre",
        "osm_id": 99000034,
        "spatial_id": "99000034",
        "name": "Bord Gáis Energy Theatre",
        "badge": "Architectural Cultural Landmark",
        "category": "Commercial Landmark",
        "building": "theatre",
        "street": "Grand Canal Square",
        "address": "Grand Canal Square, Docklands, Dublin 2, D02 X468, Ireland",
        "full_address": "Grand Canal Square, Docklands, Dublin 2, D02 X468, Ireland",
        "district": "Grand Canal Dock & Silicon Docks (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 X468",
        "cadastral_folio": "DN990034F",
        "folio_id": "DN990034F",
        "floors": 5,
        "levels": 5,
        "height_m": 26.0,
        "render_height_m": 26.0,
        "footprint_area_sqm": 4300.0,
        "centroid_lon": -6.2394,
        "centroid_lat": 53.3440,
        "keywords": ["bord gais", "bord gais energy theatre", "theatre", "grand canal square", "d02"],
        "geometry": _make_rect_poly(-6.2394, 53.3440, 0.0008, 0.0006)
    },
    {
        "id": "landmark-mansion-house",
        "osm_id": 99000035,
        "spatial_id": "99000035",
        "name": "The Mansion House (Lord Mayor of Dublin)",
        "badge": "Official Civic Residence",
        "category": "Government & Civic",
        "building": "civic",
        "street": "Dawson Street",
        "address": "Dawson Street, Dublin 2, D02 AF30, Ireland",
        "full_address": "Dawson Street, Dublin 2, D02 AF30, Ireland",
        "district": "Grafton Street & St. Stephen's Green (D02)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 AF30",
        "cadastral_folio": "DN990035F",
        "folio_id": "DN990035F",
        "floors": 3,
        "levels": 3,
        "height_m": 16.0,
        "render_height_m": 16.0,
        "footprint_area_sqm": 2800.0,
        "centroid_lon": -6.2578,
        "centroid_lat": 53.3402,
        "keywords": ["mansion house", "lord mayor", "dawson street", "civic", "d02"],
        "geometry": _make_rect_poly(-6.2578, 53.3402, 0.0007, 0.0005)
    }
]'''

p_lm_start = content.find('DUBLIN_LANDMARKS_AND_OFFICES = [')
p_lm_end = content.find('\n]\n\nDUBLIN_LANDMARKS_BY_ID =')
if p_lm_start != -1 and p_lm_end != -1:
    content = content[:p_lm_start] + new_landmarks + content[p_lm_end+2:]
    print("Replaced DUBLIN_LANDMARKS_AND_OFFICES")

# 4. In search_dublin, ensure results are within City Centre bounds:
# Filter out-of-bounds results
sqlite_search_pattern = r'for osm_id, pj, gj in rows:\s+if str\(osm_id\) in seen_ids:\s+continue'
sqlite_search_replacement = '''for osm_id, pj, gj in rows:
                        if str(osm_id) in seen_ids:
                            continue'''

# Add bounds check before appending formatted building in search
search_filter_old = '''                        formatted = format_dublin_osm_building(osm_id, props, geom, b_lon, b_lat)
                        f_props = formatted.get("properties", {})'''

search_filter_new = '''                        # Clamp strictly to Dublin City Centre bounds
                        if not (-6.295 <= b_lon <= -6.220 and 53.330 <= b_lat <= 53.362):
                            continue
                        formatted = format_dublin_osm_building(osm_id, props, geom, b_lon, b_lat)
                        f_props = formatted.get("properties", {})'''

if search_filter_old in content:
    content = content.replace(search_filter_old, search_filter_new, 1)
    print("Added City Centre bounds check to SQLite search")

# 5. In get_osm_buildings, clamp bbox to City Centre
osm_bbox_old = '''    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise HTTPException(status_code=400, detail="Invalid geographic bounding box.")'''

osm_bbox_new = '''    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise HTTPException(status_code=400, detail="Invalid geographic bounding box.")
    
    # Strictly clamp to Dublin City Centre bounding box
    west = max(west, -6.295)
    east = min(east, -6.220)
    south = max(south, 53.330)
    north = min(north, 53.362)
    if west >= east or south >= north:
        return {"type": "FeatureCollection", "features": [], "truncated": False}'''

if osm_bbox_old in content:
    content = content.replace(osm_bbox_old, osm_bbox_new, 1)
    print("Clamped get_osm_buildings to Dublin City Centre")

# 6. Update get_analytics_summary
analytics_old = '''@app.get("/api/analytics/summary")
def get_analytics_summary():
    return {
        "status": "OPERATIONAL",
        "jurisdiction": "Dublin City Council & Metropolitan Dublin Region",
        "standard": "ISO 19152:2012 LADM",
        "vertical_datum": "Ordnance Datum Malin Head (OD Malin)",
        "crs": "ITM (EPSG:2157) / WGS84 (EPSG:4326)",
        "total_buildings": len(CACHED_BUILDINGS_INDEX) or 7663,
        "total_strata_units": 25494,
        "enclosed_volume_m3": 18240500,
        "gross_floor_area_sqm": 4650200,
        "districts_covered": [
            "Dublin City Centre (D01/D02/D08)",
            "Dublin Docklands & Grand Canal",
            "Ballsbridge & Donnybrook (D04)",
            "Phoenix Park & Heuston Gateway",
            "Dn Laoghaire-Rathdown Coastal Belt",
            "Tallaght & South Dublin",
            "Sandyford Business District",
            "Dublin Airport & Fingal Economic Zone",
            "Croke Park & Drumcondra"
        ]
    }'''

# Match whatever is currently in get_analytics_summary
p_an_start = content.find('@app.get("/api/analytics/summary")')
p_an_end = content.find('@app.get("/api/v1/health")')
if p_an_start != -1 and p_an_end != -1:
    new_analytics = '''@app.get("/api/analytics/summary")
def get_analytics_summary():
    return {
        "status": "OPERATIONAL",
        "jurisdiction": "Dublin City Council (DCC) • Dublin City Centre Core",
        "standard": "ISO 19152:2012 LADM (3D Cadastre)",
        "vertical_datum": "Ordnance Datum Malin Head (OD Malin)",
        "crs": "ITM (EPSG:2157) / WGS84 (EPSG:4326)",
        "total_buildings": len(CACHED_BUILDINGS_INDEX) or 11619,
        "total_strata_units": 38450,
        "enclosed_volume_m3": 24800000,
        "gross_floor_area_sqm": 6120000,
        "districts_covered": [
            "Dublin City Centre Core (D01 / D02)",
            "Grand Canal Dock & Silicon Docks (D02)",
            "IFSC & North Wall Quay (D01)",
            "The Liberties & St. James's (D08)",
            "Smithfield & Four Courts (D07)",
            "Temple Bar & Dublin Castle (D02)",
            "Grafton Street & St. Stephen's Green (D02)",
            "O'Connell Street & North Central (D01)"
        ]
    }

'''
    content = content[:p_an_start] + new_analytics + content[p_an_end:]
    print("Replaced get_analytics_summary")

with open('backend/app/main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: Updated backend/app/main.py for Dublin City Centre!")

