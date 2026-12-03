with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "map.addSource('utilities-src'" in l:
        print(f"Start at line {i+1}")
        for j in range(i, i + 80):
            print(f"{j+1}: {lines[j].strip().encode('ascii', errors='replace').decode('ascii')}")
        break

