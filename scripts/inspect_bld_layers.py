with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos1 = text.find("id: 'buildings-3d'")
pos2 = text.find("id: 'selected-building-highlight-outline'")

print(text[pos1-50:pos2+400].encode('ascii', errors='replace').decode('ascii'))

