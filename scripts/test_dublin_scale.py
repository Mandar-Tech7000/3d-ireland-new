import urllib.request
import urllib.parse
import json

q = """[out:json][timeout:35];
(
  relation["boundary"="administrative"]["admin_level"~"^(6|7|8)"]["name"~"Dublin"](53.25,-6.45,53.45,-6.10);
);
out tags;"""

try:
    req = urllib.request.Request(
        'https://overpass-api.de/api/interpreter',
        data=urllib.parse.urlencode({'data': q}).encode('utf-8'),
        headers={'User-Agent': 'DublinCadastre/2.0'}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode('utf-8'))
        print('Administrative relations:', [el.get('tags', {}).get('name') for el in d.get('elements', [])])
except Exception as e:
    print('Error:', e)
