with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('handleSelectSearchResult')
if pos == -1:
    pos = text.find('selectSearchResult')
if pos == -1:
    pos = text.find('searchResults.map')
if pos != -1:
    print(text[pos-100:pos+1500])
