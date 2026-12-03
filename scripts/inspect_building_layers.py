with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(2210, min(len(lines), 2320)):
    safe_line = lines[idx].encode('ascii', errors='replace').decode('ascii')
    print(f"{idx+1}: {safe_line}", end="")
