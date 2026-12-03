with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r"water", text, re.IGNORECASE))
print(f"Found {len(matches)} water occurrences in index.html:")
for m in matches:
    pos = m.start()
    snippet = text[max(0, pos-40):min(len(text), pos+100)].replace('\n', ' ')
    print(f"[{pos}]: {snippet.encode('ascii', errors='replace').decode('ascii')}")
