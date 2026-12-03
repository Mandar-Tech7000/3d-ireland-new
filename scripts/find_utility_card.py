with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "selectedUtility" in line or "handleUtilityClick" in line:
            print(f"{i+1}: {line.strip()[:100]}")

