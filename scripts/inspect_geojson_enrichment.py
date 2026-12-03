import json
import sqlite3
import math
from pathlib import Path

BASE_DIR = Path("d:/dublin-3d-cadastre")
BUILDINGS_PATH = BASE_DIR / "data" / "raw" / "dublin_buildings.geojson"
SQLITE_PATH = BASE_DIR / "data" / "processed" / "osm_buildings.sqlite"

with open(BUILDINGS_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

feats = data.get("features", [])
print(f"Total features: {len(feats)}")

sample = feats[0]
print("Sample keys:", list(sample.get("properties", {}).keys()))
print("Sample props:", sample.get("properties"))

