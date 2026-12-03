import re

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)}")
matches = list(re.finditer(r"\.on\(['\"]click['\"]", text))
print(f"Found {len(matches)} click events:")
for m in matches:
    pos = m.start()
    snippet = text[pos:pos+400].replace('\n', ' ')
    print(f"[{pos}]: {snippet}\n")

