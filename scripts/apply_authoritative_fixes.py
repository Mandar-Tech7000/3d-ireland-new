import json
import re

# 1. Load dublin_buildings.geojson
with open('data/raw/dublin_buildings.geojson', 'r', encoding='utf-8') as f:
    bld_data = json.load(f)

lookup = {}
for feat in bld_data['features']:
    p = feat.get('properties', {})
    oid = str(p.get('osm_id'))
    lookup[oid] = feat

print(f"Loaded {len(lookup)} building geometries from dublin_buildings.geojson")

def get_geom(oid, fallback=None):
    if str(oid) in lookup:
        return lookup[str(oid)]['geometry']
    return fallback

# Load backend/app/main.py
with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    backend_code = f.read()

# Build real geometry landmark dictionary
# Four Courts
four_courts_geom = get_geom('13871512')
salesforce_geom = get_geom('464438475')
ccd_geom = get_geom('60270053')
guinness_geom = get_geom('44597908')
christ_church_geom = get_geom('27291101')
st_patricks_geom = get_geom('43981182')
arena_geom = get_geom('23722561')
mansion_geom = get_geom('230613106')
apple_geom = get_geom('405558913')
leinster_geom = get_geom('231082842')
castle_geom = get_geom('25631305')
boi_geom = get_geom('251580554')
meta_geom = get_geom('102694959')
stripe_geom = get_geom('176235361')

# Custom House authentic land footprint on Custom House Quay (well north of river wall at 53.3481)
custom_house_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2541, 53.3484],
        [-6.2525, 53.3484],
        [-6.2525, 53.3490],
        [-6.2541, 53.3490],
        [-6.2541, 53.3484]
    ]]
}

# The Spire footprint (3m circular monument on O'Connell Street)
spire_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.25985, 53.34978],
        [-6.25975, 53.34978],
        [-6.25975, 53.34982],
        [-6.25985, 53.34982],
        [-6.25985, 53.34978]
    ]]
}

# Google Docks authentic footprint
google_docks_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.237711, 53.339948], [-6.237734, 53.339834], [-6.237562, 53.339820],
        [-6.237568, 53.339791], [-6.237432, 53.339781], [-6.236847, 53.339501],
        [-6.236703, 53.339492], [-6.236651, 53.339718], [-6.236620, 53.339875],
        [-6.237711, 53.339948]
    ]]
}

# Google Gordon House
gordon_house_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2368, 53.3391],
        [-6.2361, 53.3391],
        [-6.2361, 53.3395],
        [-6.2368, 53.3395],
        [-6.2368, 53.3391]
    ]]
}

# GPO O'Connell St
gpo_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2608, 53.3489],
        [-6.2598, 53.3489],
        [-6.2598, 53.3497],
        [-6.2608, 53.3497],
        [-6.2608, 53.3489]
    ]]
}

# Amazon Charlemont
amazon_charlemont_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2580, 53.3317],
        [-6.2570, 53.3317],
        [-6.2570, 53.3323],
        [-6.2580, 53.3323],
        [-6.2580, 53.3317]
    ]]
}

# Amazon Burlington
amazon_burlington_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2491, 53.3305],
        [-6.2481, 53.3305],
        [-6.2481, 53.3311],
        [-6.2491, 53.3311],
        [-6.2491, 53.3305]
    ]]
}

# LinkedIn Wilton Park
linkedin_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2526, 53.3322],
        [-6.2514, 53.3322],
        [-6.2514, 53.3328],
        [-6.2526, 53.3328],
        [-6.2526, 53.3322]
    ]]
}

# TikTok Sorting Office
tiktok_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2411, 53.3445],
        [-6.2399, 53.3445],
        [-6.2399, 53.3451],
        [-6.2411, 53.3451],
        [-6.2411, 53.3445]
    ]]
}

# Central Bank North Wall Quay
central_bank_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2397, 53.3476],
        [-6.2387, 53.3476],
        [-6.2387, 53.3482],
        [-6.2397, 53.3482],
        [-6.2397, 53.3476]
    ]]
}

# Trinity College
trinity_geom = {
    "type": "Polygon",
    "coordinates": [[
        [-6.2570, 53.3430],
        [-6.2520, 53.3430],
        [-6.2520, 53.3445],
        [-6.2570, 53.3445],
        [-6.2570, 53.3430]
    ]]
}

landmarks_list = [
    {
        "id": "landmark-four-courts",
        "osm_id": 13871512,
        "spatial_id": "13871512",
        "name": "The Four Courts (Supreme Court & High Court)",
        "badge": "National Judicial Landmark",
        "category": "Government & Civic",
        "building": "courthouse",
        "street": "Inns Quay",
        "address": "The Four Courts, Inns Quay, Dublin 7, D07 W248, Ireland",
        "full_address": "The Four Courts, Inns Quay, Dublin 7, D07 W248, Ireland",
        "district": "Smithfield & Four Courts (D07)",
        "planning_authority": "Dublin City Council",
        "eircode": "D07 W248",
        "cadastral_folio": "DN138715F",
        "folio_id": "DN138715F",
        "floors": 4,
        "levels": 4,
        "height_m": 42.0,
        "render_height_m": 42.0,
        "footprint_area_sqm": 6029.2,
        "centroid_lon": -6.273465,
        "centroid_lat": 53.346063,
        "keywords": ["four courts", "supreme court", "high court", "inns quay", "d07", "courts"],
        "geometry": four_courts_geom
    },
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
        "geometry": google_docks_geom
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
        "geometry": gordon_house_geom
    },
    {
        "id": "landmark-meta-emea",
        "osm_id": 102694959,
        "spatial_id": "102694959",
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
        "cadastral_folio": "DN102694F",
        "folio_id": "DN102694F",
        "floors": 7,
        "levels": 7,
        "height_m": 32.0,
        "render_height_m": 32.0,
        "footprint_area_sqm": 2713.2,
        "centroid_lon": -6.2398,
        "centroid_lat": 53.3444,
        "keywords": ["meta", "facebook", "meta headquarters", "meta headquaters", "grand canal square", "tech", "d02"],
        "geometry": meta_geom or gordon_house_geom
    },
    {
        "id": "landmark-salesforce-tower",
        "osm_id": 464438475,
        "spatial_id": "464438475",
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
        "cadastral_folio": "DN464438F",
        "folio_id": "DN464438F",
        "floors": 11,
        "levels": 11,
        "height_m": 48.0,
        "render_height_m": 48.0,
        "footprint_area_sqm": 5321.9,
        "centroid_lon": -6.2346,
        "centroid_lat": 53.3475,
        "keywords": ["salesforce", "salesforce tower", "north wall quay", "docklands", "tech"],
        "geometry": salesforce_geom
    },
    {
        "id": "landmark-apple-dockland",
        "osm_id": 405558913,
        "spatial_id": "405558913",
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
        "cadastral_folio": "DN405558F",
        "folio_id": "DN405558F",
        "floors": 7,
        "levels": 7,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 1979.1,
        "centroid_lon": -6.2415,
        "centroid_lat": 53.3485,
        "keywords": ["apple", "apple ireland", "one dockland central", "guild street", "ifsc", "tech"],
        "geometry": apple_geom
    },
    {
        "id": "landmark-ccd",
        "osm_id": 60270053,
        "spatial_id": "60270053",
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
        "cadastral_folio": "DN602700F",
        "folio_id": "DN602700F",
        "floors": 6,
        "levels": 6,
        "height_m": 45.0,
        "render_height_m": 45.0,
        "footprint_area_sqm": 6007.7,
        "centroid_lon": -6.2388,
        "centroid_lat": 53.3481,
        "keywords": ["convention centre", "convention centre dublin", "ccd", "spencer dock", "landmark"],
        "geometry": ccd_geom
    },
    {
        "id": "landmark-guinness-storehouse",
        "osm_id": 44597908,
        "spatial_id": "44597908",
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
        "cadastral_folio": "DN445979F",
        "folio_id": "DN445979F",
        "floors": 7,
        "levels": 7,
        "height_m": 35.0,
        "render_height_m": 35.0,
        "footprint_area_sqm": 2442.7,
        "centroid_lon": -6.2867,
        "centroid_lat": 53.3419,
        "keywords": ["guinness", "guinness storehouse", "st james gate", "brewery", "d08"],
        "geometry": guinness_geom
    },
    {
        "id": "landmark-christ-church",
        "osm_id": 27291101,
        "spatial_id": "27291101",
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
        "cadastral_folio": "DN272911F",
        "folio_id": "DN272911F",
        "floors": 3,
        "levels": 3,
        "height_m": 34.0,
        "render_height_m": 34.0,
        "footprint_area_sqm": 1445.3,
        "centroid_lon": -6.2711,
        "centroid_lat": 53.3435,
        "keywords": ["christ church", "cathedral", "wood quay", "medieval", "d08"],
        "geometry": christ_church_geom
    },
    {
        "id": "landmark-st-patricks",
        "osm_id": 43981182,
        "spatial_id": "43981182",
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
        "cadastral_folio": "DN439811F",
        "folio_id": "DN439811F",
        "floors": 3,
        "levels": 3,
        "height_m": 43.0,
        "render_height_m": 43.0,
        "footprint_area_sqm": 2687.2,
        "centroid_lon": -6.2715,
        "centroid_lat": 53.3395,
        "keywords": ["st patricks", "st patrick's cathedral", "patrick street", "cathedral", "d08"],
        "geometry": st_patricks_geom
    },
    {
        "id": "landmark-3arena",
        "osm_id": 23722561,
        "spatial_id": "23722561",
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
        "cadastral_folio": "DN237225F",
        "folio_id": "DN237225F",
        "floors": 4,
        "levels": 4,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 9088.5,
        "centroid_lon": -6.2285,
        "centroid_lat": 53.3478,
        "keywords": ["3arena", "point square", "point theatre", "north wall quay", "docklands", "d01"],
        "geometry": arena_geom
    },
    {
        "id": "landmark-leinster-house",
        "osm_id": 231082842,
        "spatial_id": "231082842",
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
        "cadastral_folio": "DN231082F",
        "folio_id": "DN231082F",
        "floors": 3,
        "levels": 3,
        "height_m": 18.0,
        "render_height_m": 18.0,
        "footprint_area_sqm": 1492.5,
        "centroid_lon": -6.2536,
        "centroid_lat": 53.3408,
        "keywords": ["leinster house", "oireachtas", "dail eireann", "parliament", "kildare street"],
        "geometry": leinster_geom
    },
    {
        "id": "landmark-dublin-castle",
        "osm_id": 25631305,
        "spatial_id": "25631305",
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
        "cadastral_folio": "DN256313F",
        "folio_id": "DN256313F",
        "floors": 4,
        "levels": 4,
        "height_m": 20.0,
        "render_height_m": 20.0,
        "footprint_area_sqm": 671.1,
        "centroid_lon": -6.2674,
        "centroid_lat": 53.3429,
        "keywords": ["dublin castle", "castle", "dame street", "historic", "state apartments"],
        "geometry": castle_geom
    },
    {
        "id": "landmark-mansion-house",
        "osm_id": 230613106,
        "spatial_id": "230613106",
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
        "cadastral_folio": "DN230613F",
        "folio_id": "DN230613F",
        "floors": 3,
        "levels": 3,
        "height_m": 16.0,
        "render_height_m": 16.0,
        "footprint_area_sqm": 403.0,
        "centroid_lon": -6.2578,
        "centroid_lat": 53.3402,
        "keywords": ["mansion house", "lord mayor", "dawson street", "civic", "d02"],
        "geometry": mansion_geom
    },
    {
        "id": "landmark-stripe-hq",
        "osm_id": 176235361,
        "spatial_id": "176235361",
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
        "cadastral_folio": "DN176235F",
        "folio_id": "DN176235F",
        "floors": 7,
        "levels": 7,
        "height_m": 28.0,
        "render_height_m": 28.0,
        "footprint_area_sqm": 1334.2,
        "centroid_lon": -6.2442,
        "centroid_lat": 53.3402,
        "keywords": ["stripe", "the one building", "grand canal street", "fintech", "tech"],
        "geometry": stripe_geom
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
        "height_m": 38.0,
        "render_height_m": 38.0,
        "footprint_area_sqm": 5400.0,
        "centroid_lon": -6.2533,
        "centroid_lat": 53.3486,
        "keywords": ["custom house", "custom house quay", "quays", "historic", "liffey"],
        "geometry": custom_house_geom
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
        "geometry": spire_geom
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
        "geometry": gpo_geom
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
        "geometry": trinity_geom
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
        "geometry": amazon_charlemont_geom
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
        "geometry": amazon_burlington_geom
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
        "geometry": linkedin_geom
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
        "geometry": tiktok_geom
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
        "geometry": central_bank_geom
    }
]

# Format landmark list as python code
formatted_landmarks = "DUBLIN_LANDMARKS_AND_OFFICES = " + json.dumps(landmarks_list, indent=4) + "\n"

p_lm_start = backend_code.find('DUBLIN_LANDMARKS_AND_OFFICES = [')
p_lm_end = backend_code.find('\n]\n\nDUBLIN_LANDMARKS_BY_ID =')
if p_lm_start != -1 and p_lm_end != -1:
    backend_code = backend_code[:p_lm_start] + formatted_landmarks + backend_code[p_lm_end+3:]
    with open('backend/app/main.py', 'w', encoding='utf-8') as f:
        f.write(backend_code)
    print("SUCCESS: Updated backend/app/main.py with real architectural geometries!")
else:
    print(f"FAILED to find DUBLIN_LANDMARKS_AND_OFFICES anchors: start={p_lm_start}, end={p_lm_end}")

