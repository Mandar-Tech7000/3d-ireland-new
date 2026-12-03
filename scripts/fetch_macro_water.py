import urllib.request
import urllib.parse
import json
import os

BBOX = "53.3100,-6.3800,53.3900,-6.1700"

def fetch_macro_water():
    print(f"Fetching macro waterways for Whole Dublin ({BBOX})...")
    q = f"""[out:json][timeout:50];
(
  way["natural"="water"]({BBOX});
  way["waterway"~"^(river|riverbank|canal|dock)"]({BBOX});
  relation["natural"="water"]({BBOX});
  relation["waterway"~"^(river|riverbank|canal|dock)"]({BBOX});
);
out geom;"""
    data = urllib.parse.urlencode({"data": q}).encode("utf-8")
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=data, headers={"User-Agent": "WholeDublinCadastre/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            elements = res.get("elements", [])
            print(f"Fetched {len(elements)} water elements for Whole Dublin.")
            
            features = []
            for el in elements:
                tags = el.get("tags", {})
                name = tags.get("name", "Dublin Waterway")
                if el.get("type") == "way":
                    geom = el.get("geometry", [])
                    if len(geom) >= 3:
                        coords = [[pt["lon"], pt["lat"]] for pt in geom]
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])
                        features.append({
                            "type": "Feature",
                            "geometry": {
                                "type": "Polygon",
                                "coordinates": [coords]
                            },
                            "properties": {
                                "name": name,
                                "water_type": tags.get("water", tags.get("waterway", "water")),
                                "natural": "water"
                            }
                        })
                    elif len(geom) == 2:
                        coords = [[pt["lon"], pt["lat"]] for pt in geom]
                        features.append({
                            "type": "Feature",
                            "geometry": {
                                "type": "LineString",
                                "coordinates": coords
                            },
                            "properties": {
                                "name": name,
                                "water_type": tags.get("waterway", "canal")
                            }
                        })

            print(f"Processed {len(features)} water features.")
            if len(features) > 20:
                out_path = os.path.join("data", "raw", "dublin_water.geojson")
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump({"type": "FeatureCollection", "features": features}, f)
                print(f"Successfully saved to {out_path}")
            return len(features)
    except Exception as e:
        print(f"Overpass error: {e}")
        return 0

if __name__ == "__main__":
    fetch_macro_water()
