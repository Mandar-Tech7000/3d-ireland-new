import sys
sys.path.insert(0, '.')
from backend.app.main import DUBLIN_LANDMARKS_AND_OFFICES

print(f"Total: {len(DUBLIN_LANDMARKS_AND_OFFICES)}")
for lm in DUBLIN_LANDMARKS_AND_OFFICES:
    lon = lm["centroid_lon"]
    lat = lm["centroid_lat"]
    in_box = (-6.295 <= lon <= -6.220) and (53.330 <= lat <= 53.362)
    print(f"{lm['id']}: ({lon}, {lat}) -> {'IN CITY CENTRE' if in_box else 'OUTSIDE'}")
