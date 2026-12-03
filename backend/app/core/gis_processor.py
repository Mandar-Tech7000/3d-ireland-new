from shapely.geometry import Polygon
from pyproj import Transformer

wgs84_to_itm = Transformer.from_crs("EPSG:4326", "EPSG:2157", always_xy=True)
itm_to_wgs84 = Transformer.from_crs("EPSG:2157", "EPSG:4326", always_xy=True)

def clean_and_validate_polygon(poly: Polygon) -> Polygon:
    if not poly.is_valid:
        poly = poly.buffer(0)
    return poly

def compute_itm_metrics(poly_wgs84: Polygon):
    coords_itm = [wgs84_to_itm.transform(x, y) for x, y in poly_wgs84.exterior.coords]
    poly_itm = Polygon(coords_itm)
    return {
        "area_sqm": round(poly_itm.area, 2),
        "perimeter_m": round(poly_itm.length, 2),
        "easting_itm": round(poly_itm.centroid.x, 2),
        "northing_itm": round(poly_itm.centroid.y, 2),
        "centroid_lon": round(poly_wgs84.centroid.x, 6),
        "centroid_lat": round(poly_wgs84.centroid.y, 6)
    }
