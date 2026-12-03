with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'const getCategoryIcon' in l or 'const getCategoryLabel' in l:
        for j in range(i, i+30):
            print(f"{j+1}: {lines[j].strip().encode('ascii', errors='replace').decode('ascii')}")
        break

