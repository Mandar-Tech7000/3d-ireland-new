with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def find_dublin_building_at_point' in l:
        for j in range(i, min(len(lines), i + 45)):
            print(f"{j+1}: {lines[j]}", end="")
        break

