with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("map.on('click', 'osm-buildings-3d'")
if pos != -1:
    print(text[pos+3700:pos+5000])
