with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(1260, 1285):
    print(f"{idx+1}: {lines[idx]}", end="")
