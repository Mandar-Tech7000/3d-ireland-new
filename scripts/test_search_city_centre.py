import sys
sys.path.insert(0, '.')
from backend.app.main import search_dublin

for q in ['google', 'google headquaters', 'meta', 'amazon', 'stripe', 'four courts', 'guinness', 'trinity']:
    res = search_dublin(q)
    print(f"Search: '{q}' -> count: {res['count']}")
    for r in res['results'][:2]:
        print(f"   Name: {r['name']}")
        print(f"   Address: {r['address']}")
        print(f"   District: {r['district']} | Authority: {r['planning_authority']}")

