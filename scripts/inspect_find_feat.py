with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(380, 435):
    print(f"{idx+1}: {lines[idx]}", end="")
