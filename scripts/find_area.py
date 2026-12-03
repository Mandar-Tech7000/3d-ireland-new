with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "calculate_polygon_area" in line or "area_sqm" in line or "footprint_area" in line:
            print(f"{i+1}: {line.strip()[:100]}")

