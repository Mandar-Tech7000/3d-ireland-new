with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Search for #00f0ff in index.html
import re
matches = list(re.finditer(r"#00f0ff", text))
print(f"Found {len(matches)} matches for #00f0ff:")
for m in matches:
    pos = m.start()
    print(f"[{pos}]: {text[pos-60:pos+120].replace('\n', ' ')}")

