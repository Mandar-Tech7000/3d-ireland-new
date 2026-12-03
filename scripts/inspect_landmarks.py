import json
import re

with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_start = text.find('DUBLIN_LANDMARKS_AND_OFFICES = [')
pos_end = text.find('\n]\n\nDUBLIN_LANDMARKS_BY_ID =')

print(f"Start: {pos_start}, End: {pos_end}")
lms = text[pos_start:pos_end+2]
ids = re.findall(r'"id":\s*"([^"]+)"', lms)
print(f"Total landmarks: {len(ids)}")
for lid in ids:
    print(f" - {lid}")

