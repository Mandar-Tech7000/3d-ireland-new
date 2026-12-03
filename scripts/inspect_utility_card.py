with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find("selectedUtility && (")
if pos != -1:
    print(text[pos+1600:pos+3200].encode('ascii', errors='replace').decode('ascii'))
