with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'DUBLIN_ROADS_INDEX' in l:
        print(f"Line {i+1}: {repr(l)}")
