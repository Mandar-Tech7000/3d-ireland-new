with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r"['\"]line-color['\"]:\s*['\"]([^'\"]+)['\"]", text))
print(f"Found {len(matches)} line-color entries:")
for m in matches:
    pos = m.start()
    print(f"[{pos}]: {m.group(1)} -> {text[pos-80:pos+80].replace(chr(10), ' ')}")

