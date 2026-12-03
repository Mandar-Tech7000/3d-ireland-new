with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

print(text[127000:127500].encode('ascii', errors='replace').decode('ascii'))

