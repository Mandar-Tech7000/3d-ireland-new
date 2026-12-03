with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("// RETURN TO STANDARD SURFACE CADASTRE")
if pos != -1:
    print(text[pos:pos+2500].encode('ascii', errors='replace').decode('ascii'))
