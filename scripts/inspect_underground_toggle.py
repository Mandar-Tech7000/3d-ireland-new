with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('if (nextMode) {')
if pos != -1:
    print(text[pos:pos+1500])
