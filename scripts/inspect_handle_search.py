with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(1865, 1895):
    print(f"{idx+1}: {lines[idx]}", end="")
