with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("window.highlightBuildingOnMap = (feat) =>")
if pos != -1:
    print(text[pos:pos+1500].encode('ascii', errors='replace').decode('ascii'))

