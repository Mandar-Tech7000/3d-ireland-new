with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [line for line in text.split('\n') if 'ArchitecturalDigitalTwinRenderer' in line or 'class Architectural' in line]
print(matches)
