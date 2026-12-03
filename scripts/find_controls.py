with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "mapboxgl-ctrl" in line or "maplibregl-ctrl" in line or "StatusBar" in line or "NavigationControl" in line:
            print(f"{i+1}: {line.strip()[:100]}")

