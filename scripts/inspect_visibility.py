with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'sourceLayerVisibility' in line:
        print(f"{i+1}: {lines[i].strip()[:100]}")
