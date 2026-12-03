import re

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

matches = list(re.finditer(r"isUndergroundModeActive", text))
print(f"Found {len(matches)} matches for isUndergroundModeActive:")
for m in matches:
    pos = m.start()
    snippet = text[max(0, pos-100):min(len(text), pos+200)].replace('\n', ' ')
    print(f"[{pos}]: {snippet}\n")

