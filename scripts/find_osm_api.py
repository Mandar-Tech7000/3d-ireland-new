with open("backend/app/main.py", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "building" in line or "/api/osm" in line:
            print(f"{i+1}: {line.strip()[:100]}")

