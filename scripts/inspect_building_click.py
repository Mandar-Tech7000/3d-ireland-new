with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "'osm-buildings-3d'" in line and "'click'" in line:
        for j in range(max(0, i-5), min(len(lines), i+60)):
            safe_line = lines[j].encode('ascii', errors='replace').decode('ascii')
            print(f"{j+1}: {safe_line}", end="")
        break
