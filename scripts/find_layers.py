with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "fill-extrusion" in line or "parcels" in line or "highlight" in line:
            if "addLayer" in line or "id:" in line or "type:" in line:
                print(f"{i+1}: {line.strip()[:100]}")

