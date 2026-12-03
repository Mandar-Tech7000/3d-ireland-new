with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r"id:\s*['\"][^'\"]*outline[^'\"]*['\"]", text))
print(f"Found {len(matches)} outline layers:")
for m in matches:
    pos = m.start()
    print(f"[{pos}]: {text[pos:pos+300].replace(chr(10), ' ')}")

