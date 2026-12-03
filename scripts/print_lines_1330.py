with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1328, 1338):
    print(f"{i+1}: {repr(lines[i])}")
