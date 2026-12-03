from backend.app.main import _find_building_feature
from backend.app.core.cadastre_service import generate_dublin_building_cadastre
import json

f1 = _find_building_feature("544712383")
print("Building 544712383 Name:", f1["properties"]["name"])
print("Building 544712383 Address:", f1["properties"]["address"])
print("Building 544712383 Council:", f1["properties"]["planning_authority"])

f2 = _find_building_feature("osm--6.395-53.382")
print("Coordinate building Name:", f2["properties"]["name"])
print("Coordinate building Address:", f2["properties"]["address"])
print("Coordinate building Council:", f2["properties"]["planning_authority"])

cad = generate_dublin_building_cadastre(f1["properties"])
print("Cadastre floors count:", len(cad["floors"]))
print("Cadastre street:", cad["street"])
