with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "bottom:" in line or "bottom: 0" in line or "bottom: 1" in line:
            print(f"{i+1}: {line.strip()[:100]}")

