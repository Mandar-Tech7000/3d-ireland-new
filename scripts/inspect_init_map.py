with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("window.mapInstance = map;")
if pos != -1:
    print(text[pos-100:pos+600].encode('ascii', errors='replace').decode('ascii'))
