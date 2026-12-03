with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'handleToggleUnderground' in line:
        for j in range(max(0, i-2), min(len(lines), i+60)):
            safe_line = lines[j].encode('ascii', errors='replace').decode('ascii')
            print(f"{j+1}: {safe_line}", end="")
        break
