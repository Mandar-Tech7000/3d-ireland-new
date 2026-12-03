with open('scripts/generate_authoritative_dublin_infrastructure.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'def add_pipe.*?\{.*?\}', text, re.DOTALL)
if matches:
    print(matches[0][:800])

