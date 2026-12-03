with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("id: 'osm-buildings-3d'")
if pos != -1:
    print(text[pos+1000:pos+2500].encode('ascii', errors='replace').decode('ascii'))
