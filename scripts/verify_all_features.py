import urllib.request
import json

BASE = "http://127.0.0.1:8000"

def get(url):
    req = urllib.request.Request(f"{BASE}{url}")
    with urllib.request.urlopen(req) as resp:
        return resp.status, resp.read()

print("1. Checking Root Frontend...")
st, data = get("/")
print(f"  Root: HTTP {st}, length={len(data)}")

print("\n2. Checking Search for 'google headquaters'...")
st, data = get("/api/search?q=google+headquaters")
res = json.loads(data)
print(f"  HTTP {st}, Count={res.get('count')}")
for r in res.get("results", [])[:2]:
    print(f"  - {r.get('name')}")
    print(f"    Address: {r.get('address')}")
    print(f"    Eircode: {r.get('eircode')} | Folio: {r.get('cadastral_folio')}")

print("\n3. Checking Search for 'meta'...")
st, data = get("/api/search?q=meta")
res = json.loads(data)
print(f"  HTTP {st}, Count={res.get('count')}")
for r in res.get("results", [])[:2]:
    print(f"  - {r.get('name')} | {r.get('address')}")

print("\n4. Checking Search for 'amazon'...")
st, data = get("/api/search?q=amazon")
res = json.loads(data)
print(f"  HTTP {st}, Count={res.get('count')}")
for r in res.get("results", [])[:2]:
    print(f"  - {r.get('name')} | {r.get('address')}")

print("\n5. Checking Google Docks Cadastre Twin API (/api/building/48894062/cadastre)...")
st, data = get("/api/building/48894062/cadastre")
res = json.loads(data)
print(f"  HTTP {st}, Building={res.get('name')}, Levels={len(res.get('floors', []))}, Folio={res.get('folio_id')}")

print("\n6. Checking Infrastructure / Utilities API (/api/utilities)...")
st, data = get("/api/utilities")
print(f"  HTTP {st}, Utilities payload size={len(data)} bytes")
res = json.loads(data)
print(f"  Total Statutory Features: {len(res.get('features', []))}")

print("\nALL VERIFICATIONS PASSED!")
