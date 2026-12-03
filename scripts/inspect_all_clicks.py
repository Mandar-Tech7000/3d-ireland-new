with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if ".on('click'" in line or '.on("click"' in line:
        safe_line = lines[i].encode('ascii', errors='replace').decode('ascii')
        print(f"{i+1}: {safe_line.strip()}")
