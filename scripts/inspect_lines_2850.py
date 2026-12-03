with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for j in range(2850, 2920):
    safe = lines[j].strip().encode('ascii', errors='replace').decode('ascii')
    print(f"{j+1}: {safe}")

