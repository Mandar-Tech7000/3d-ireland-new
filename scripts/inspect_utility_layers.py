with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "map.on('click', layerId, handleUtilityClick)" in line or "handleUtilityClick" in line:
        for j in range(max(0, i - 15), min(len(lines), i + 45)):
            safe_line = lines[j].encode('ascii', errors='replace').decode('ascii')
            print(f"{j+1}: {safe_line}", end="")
        break

