with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'loadBuilding(' in l:
        print(f"loadBuilding at line {i+1}")
        for j in range(i, i + 50):
            print(f"{j+1}: {lines[j].strip().encode('ascii', errors='replace').decode('ascii')}")
        break

