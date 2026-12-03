import urllib.request
import json

# 1. Blanchardstown residential house
res1 = json.loads(urllib.request.urlopen('http://localhost:8000/api/osm/building-at-point?lon=-6.39&lat=53.385').read())
sp_id = res1['properties']['spatial_id']
print('Blanchardstown building:', res1['properties']['name'])
print('  Address:', res1['properties']['address'])
print('  Council:', res1['properties']['planning_authority'])

# 2. Cadastre for that building
res2 = json.loads(urllib.request.urlopen(f'http://localhost:8000/api/building/{sp_id}/cadastre').read())
print('Cadastre 3D record:', res2['name'])
print('  Floors:', res2['floors_count'], 'Total Units:', res2['total_units_count'], 'Folio:', res2['folio_id'])

# 3. Tallaght Centre
res3 = json.loads(urllib.request.urlopen('http://localhost:8000/api/osm/building-at-point?lon=-6.372&lat=53.287').read())
print('Tallaght building:', res3['properties']['name'])
print('  Address:', res3['properties']['address'])
print('  Council:', res3['properties']['planning_authority'])

