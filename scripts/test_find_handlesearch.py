with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'const handleSearch = \(q\) => \{.*?setSearchResults\(matched\);\s*\};', text, re.DOTALL)
if m:
    print("Found handleSearch block:", len(m.group(0)), "chars")
else:
    print("Could not find handleSearch block")
