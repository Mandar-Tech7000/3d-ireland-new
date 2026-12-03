import re

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = re.compile(r'<div style=\{\{\s*background:\s*\'rgba\(28,\s*40,\s*54,\s*0\.92\)\'.*?Front Elevation\s*<\/button>', re.DOTALL)
m = pattern.search(text)
if m:
    print("Found navigation block:", len(m.group(0)))
else:
    print("Not found")
