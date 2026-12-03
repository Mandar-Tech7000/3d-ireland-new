import hashlib

def generate_irish_3d_vpid(
    eircode_routing: str,
    lon: float,
    lat: float,
    tier: str,
    level: int,
    unit_id: str
) -> str:
    routing_clean = (eircode_routing.split()[0] if " " in eircode_routing else eircode_routing)[:3].upper()
    if not routing_clean.startswith("D"):
        routing_clean = "D02"

    coord_str = f"{lon:.6f}:{lat:.6f}"
    spatial_token = hashlib.sha256(coord_str.encode()).hexdigest()[:10].upper()
    tier_clean = tier.upper()[0] if tier.upper() in ["A", "S", "U", "R"] else "A"
    level_str = f"{level:04d}" if level >= 0 else f"B{abs(level):03d}"
    unit_str = unit_id.upper().replace("-", "").replace(" ", "").zfill(5)[:5]

    return f"IE-{routing_clean}-{spatial_token}-{tier_clean}-{level_str}-{unit_str}"

def generate_tailte_folio_substratum(folio_id: str, floor_number: int, unit_id: str) -> str:
    lvl_prefix = f"FL{floor_number:02d}" if floor_number >= 0 else f"BM{abs(floor_number):02d}"
    return f"{folio_id}/{lvl_prefix}-{unit_id}"
