with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'@app\.(get|post)\(["\']([^"\']+)["\']', text)
for m in matches:
    print(m)
