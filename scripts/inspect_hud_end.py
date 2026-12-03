with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(3560, min(len(lines), 3650)):
    safe_line = lines[idx].encode('ascii', errors='replace').decode('ascii')
    print(f"{idx+1}: {safe_line}", end="")
