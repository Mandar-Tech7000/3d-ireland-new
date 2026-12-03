import json
import re

# Test curated landmarks list
LANDMARKS = [
    {
        "id": "landmark-google-docks",
        "osm_id": 48894062,
        "spatial_id": "48894062",
        "name": "Google Ireland European Headquarters (Google Docks)",
        "badge": "Corporate Tech HQ",
        "category": "corporate_hq",
        "street": "44 Barrow Street",
        "address": "Google Docks, 44 Barrow Street, Grand Canal Dock, Dublin 4, D04 V4X7, Ireland",
        "district": "Dublin 4 (South Docklands)",
        "planning_authority": "Dublin City Council",
        "eircode": "D04 V4X7",
        "cadastral_folio": "DN488940F",
        "floors": 14,
        "height_m": 67.0,
        "centroid_lon": -6.23771,
        "centroid_lat": 53.339948,
        "keywords": ["google", "google docks", "google headquarters", "google headquaters", "montevetro", "barrow street"]
    },
    {
        "id": "landmark-meta-emea",
        "osm_id": 99000001,
        "spatial_id": "99000001",
        "name": "Meta / Facebook EMEA Headquarters",
        "badge": "Corporate Tech HQ",
        "category": "corporate_hq",
        "street": "4 Grand Canal Square",
        "address": "4 Grand Canal Square, Grand Canal Dock, Dublin 2, D02 X468, Ireland",
        "district": "Dublin 2 (Docklands)",
        "planning_authority": "Dublin City Council",
        "eircode": "D02 X468",
        "cadastral_folio": "DN990001F",
        "floors": 7,
        "height_m": 32.0,
        "centroid_lon": -6.2398,
        "centroid_lat": 53.3444,
        "keywords": ["meta", "facebook", "meta headquarters", "grand canal square"]
    }
]

def test_query(q):
    q_norm = q.lower().strip()
    results = []
    for lm in LANDMARKS:
        if any(k in q_norm or q_norm in k for k in lm["keywords"]):
            results.append(lm)
    return results

print("Search 'google headquaters':", len(test_query("google headquaters")))
print("Search 'meta':", len(test_query("meta")))
