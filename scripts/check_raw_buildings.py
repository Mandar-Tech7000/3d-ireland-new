import json

for fname in ['data/raw/buildings/city_centre_raw.json', 'data/raw/buildings/historic_west_raw.json', 'data/raw/buildings/docklands_raw.json']:
    with open(fname, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"{fname}: {len(data.get('elements', data.get('features', [])))} items")
    items = data.get('elements', data.get('features', []))
    for it in items:
        tags = it.get('tags', it.get('properties', {}))
        name = tags.get('name', '')
        if 'four courts' in name.lower() or 'custom house' in name.lower() or 'gpo' in name.lower():
            print(f"  Found in {fname}: {it.get('id')} -> {name}")

