with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'class ArchitecturalDigitalTwinRenderer' in line:
        for j in range(i, min(len(lines), i+150)):
            safe_line = lines[j].encode('ascii', errors='replace').decode('ascii')
            print(f"{j+1}: {safe_line}", end="")
        break
