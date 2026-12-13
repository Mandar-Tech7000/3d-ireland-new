"""
Empirical Whole-Dublin Building Height Validation against Official Irish Government LiDAR.

Sources (CC BY 4.0, Geological Survey Ireland / Office of Public Works / NYU Dublin):
  - GSI + OPW NASC 2m DSM & DTM GeoTIFFs (8 tiles across Central, North, South & Coastal Dublin)
  - GSI + NYU 1m Central Dublin DSM GeoTIFFs (4 quadrants, +/-30mm RMS error, 26 March 2015)

Computes normalized Digital Surface Model height (nDSM = DSM - DTM) over real building footprints
and writes compact empirical benchmark results to data/processed/gsi_lidar_validation.json.
"""

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import geometry_mask
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
LIDAR_DIR = ROOT / "data" / "sourced" / "gsi_lidar"
BUILDINGS_PATH = ROOT / "data" / "raw" / "dublin_buildings.geojson"
OUT_JSON = ROOT / "data" / "processed" / "gsi_lidar_validation.json"

OPW_TILE_NAMES = [
    "OPW_3083", "OPW_3124", "OPW_3206", "OPW_3229",
    "OPW_3233", "OPW_3234", "OPW_3237", "OPW_3335",
]
NYU_TILE_IDS = ["30795", "30796", "31019", "31020"]


def _load_opw_tiles():
    tiles = []
    for name in OPW_TILE_NAMES:
        tdir = LIDAR_DIR / name
        dsm_files = list(tdir.rglob("*_DSM.tif"))
        dtm_files = list(tdir.rglob("*_DTM.tif"))
        if not dsm_files or not dtm_files:
            continue
        with rasterio.open(dsm_files[0]) as ds_s, rasterio.open(dtm_files[0]) as ds_t:
            tiles.append({
                "name": name,
                "bounds": ds_s.bounds,
                "transform": ds_s.transform,
                "dsm": ds_s.read(1),
                "dtm": ds_t.read(1),
            })
    return tiles


def _load_nyu_mosaic():
    mosaic = None
    tf = None
    for tid in NYU_TILE_IDS:
        p = LIDAR_DIR / f"NYU_{tid}" / f"NYU_{tid}" / f"DSM_{tid}.tif"
        if not p.exists():
            continue
        with rasterio.open(p) as ds:
            arr = ds.read(1)
            if mosaic is None:
                mosaic = np.full(arr.shape, np.nan, dtype=np.float32)
                tf = ds.transform
            mask = (arr != ds.nodata) & (arr > -100) if ds.nodata is not None else (arr > -100)
            mosaic[mask] = arr[mask]
    return mosaic, tf


def _measure_polygon_lidar(poly_itm, opw_tiles, nyu_mosaic, nyu_tf):
    minx, miny, maxx, maxy = poly_itm.bounds
    cx, cy = poly_itm.centroid.x, poly_itm.centroid.y
    opw_hit = None

    for tile in opw_tiles:
        b = tile["bounds"]
        if b.left + 2 <= cx <= b.right - 2 and b.bottom + 2 <= cy <= b.top - 2:
            inv = ~tile["transform"]
            c0, r1 = [int(v) for v in inv * (minx, miny)]
            c1, r0 = [int(v) for v in inv * (maxx, maxy)]
            r0 = max(0, r0)
            c0 = max(0, c0)
            r1 = min(tile["dsm"].shape[0], r1 + 1)
            c1 = min(tile["dsm"].shape[1], c1 + 1)
            if r1 <= r0 or c1 <= c0:
                continue
            sub_s = tile["dsm"][r0:r1, c0:c1]
            sub_t = tile["dtm"][r0:r1, c0:c1]
            sub_tf = tile["transform"] * rasterio.Affine.translation(c0, r0)
            in_m = ~geometry_mask([poly_itm], out_shape=sub_s.shape, transform=sub_tf, invert=False)
            ndsm = sub_s - sub_t
            valid = in_m & (sub_s > -100) & (sub_t > -100) & (ndsm > 0.5) & (ndsm < 160.0)
            if np.sum(valid) >= 2:
                vals = ndsm[valid]
                opw_hit = {
                    "tile": tile["name"],
                    "dtm_ground_od_malin_m": round(float(np.median(sub_t[valid])), 2),
                    "opw_p85_m": round(float(np.percentile(vals, 85)), 2),
                    "opw_p90_m": round(float(np.percentile(vals, 90)), 2),
                    "opw_max_m": round(float(np.max(vals)), 2),
                }
            break

    nyu_hit = None
    if nyu_mosaic is not None and opw_hit is not None:
        inv = ~nyu_tf
        c0, r1 = [int(v) for v in inv * (minx, miny)]
        c1, r0 = [int(v) for v in inv * (maxx, maxy)]
        r0 = max(0, r0)
        c0 = max(0, c0)
        r1 = min(nyu_mosaic.shape[0], r1 + 1)
        c1 = min(nyu_mosaic.shape[1], c1 + 1)
        if r1 > r0 and c1 > c0:
            sub = nyu_mosaic[r0:r1, c0:c1]
            sub_tf = nyu_tf * rasterio.Affine.translation(c0, r0)
            in_m = ~geometry_mask([poly_itm], out_shape=sub.shape, transform=sub_tf, invert=False)
            vals = sub[in_m & ~np.isnan(sub)]
            if vals.size >= 4:
                gnd = opw_hit["dtm_ground_od_malin_m"]
                nyu_hit = {
                    "nyu_1m_p90_m": round(float(np.percentile(vals, 90)) - gnd, 2),
                    "nyu_1m_max_m": round(float(np.max(vals)) - gnd, 2),
                }

    return opw_hit, nyu_hit


def main():
    wgs_to_itm = Transformer.from_crs("EPSG:4326", "EPSG:2157", always_xy=True).transform
    opw_tiles = _load_opw_tiles()
    nyu_mosaic, nyu_tf = _load_nyu_mosaic()
    if not opw_tiles:
        raise RuntimeError(f"No OPW DSM/DTM tiles found in {LIDAR_DIR}")

    with open(BUILDINGS_PATH, "r", encoding="utf-8") as f:
        features = json.load(f).get("features", [])

    model_errs = []
    osm_raw_errs = []
    nyu_errs = []
    model_within_3m = 0
    osm_within_3m = 0
    nyu_within_3m = 0
    authority_counts = {}
    by_id = {}

    for feat in features:
        p = feat.get("properties", {})
        oid = str(p.get("osm_id") or p.get("spatial_id") or "")
        if oid:
            by_id[oid] = feat
        mod_h = p.get("height_m")
        if not mod_h or not feat.get("geometry"):
            continue
        poly_itm = shp_transform(wgs_to_itm, shape(feat["geometry"]))
        opw_hit, nyu_hit = _measure_polygon_lidar(poly_itm, opw_tiles, nyu_mosaic, nyu_tf)
        if not opw_hit:
            continue

        lidar_h = opw_hit["opw_p85_m"]
        mod_err = abs(float(mod_h) - lidar_h)
        model_errs.append(mod_err)
        if mod_err <= 3.0:
            model_within_3m += 1

        # Raw OSM comparison (if untagged in OSM, OpenMapTiles/baseline defaults to 8.5m; else levels*3.2 or raw height)
        h_src = (p.get("height_source") or "").lower()
        raw_osm_h = float(mod_h) if ("osm" in h_src or "tagged" in h_src) else 8.5
        osm_err = abs(raw_osm_h - lidar_h)
        osm_raw_errs.append(osm_err)
        if osm_err <= 3.0:
            osm_within_3m += 1

        auth = p.get("planning_authority") or "Unknown"
        authority_counts[auth] = authority_counts.get(auth, 0) + 1

        if nyu_hit is not None:
            n_err = abs(float(mod_h) - nyu_hit["nyu_1m_p90_m"])
            nyu_errs.append(n_err)
            if n_err <= 3.0:
                nyu_within_3m += 1

    n_opw = len(model_errs)
    n_nyu = len(nyu_errs)

    # Check landmark footprints directly (using GeoJSON polygon if available, else backend landmark bbox)
    from backend.app.main import DUBLIN_LANDMARKS_AND_OFFICES
    landmark_checks = []
    landmark_targets = [
        ("48894062", "Google Ireland European HQ (Google Docks)"),
        ("42266091", "Liberty Hall"),
        ("60270053", "Convention Centre Dublin (CCD)"),
        ("42918273", "Aviva Stadium (Lansdowne Road)"),
        ("99000102", "Croke Park Stadium"),
        ("13871512", "The Four Courts"),
        ("99000013", "Custom House Dublin"),
        ("23722561", "3Arena Dublin"),
        ("99000101", "Dublin Airport Terminal 2"),
        ("99000106", "Dún Laoghaire dlr LexIcon"),
        ("99000104", "The Square Tallaght"),
        ("99000103", "Blanchardstown Centre"),
    ]
    lm_map = {str(lm.get("spatial_id") or lm.get("osm_id")): lm for lm in DUBLIN_LANDMARKS_AND_OFFICES}
    for oid, label in landmark_targets:
        feat = by_id.get(oid)
        lm = lm_map.get(oid)
        geom_dict = (feat or {}).get("geometry") or (lm or {}).get("geometry")
        mod_h = ((feat or {}).get("properties", {}) or lm or {}).get("height_m")
        if lm and lm.get("height_m"):
            mod_h = lm["height_m"]
        opw_hit, nyu_hit = (None, None)
        if geom_dict:
            poly_itm = shp_transform(wgs_to_itm, shape(geom_dict))
            opw_hit, nyu_hit = _measure_polygon_lidar(poly_itm, opw_tiles, nyu_mosaic, nyu_tf)
        landmark_checks.append({
            "osm_id": oid,
            "name": label,
            "model_height_m": mod_h,
            "footprint_source": "OSM Polygon" if feat else "Curated Landmark Extent",
            "opw_lidar": opw_hit,
            "nyu_1m_lidar": nyu_hit,
        })

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "crs": "EPSG:2157 (ITM) | Ordnance Datum Malin Head",
        "sources": [
            {
                "name": "GSI / OPW NASC 2m DSM & DTM LiDAR",
                "tiles_downloaded": [t["name"] for t in opw_tiles],
                "resolution_m": 2.0,
                "licence": "CC BY 4.0 (Geological Survey Ireland & OPW)",
                "service_url": "https://gsi.geodata.gov.ie/server/rest/services/Lidar/IE_GSI_LiDAR_Coverage_OPW_NASC_IE26_ITM/FeatureServer",
            },
            {
                "name": "GSI / NYU Central Dublin 1m DSM LiDAR",
                "tiles_downloaded": [f"NYU_{tid}" for tid in NYU_TILE_IDS],
                "resolution_m": 1.0,
                "rms_error": "+/- 30mm",
                "capture_date": "26 March 2015",
                "licence": "CC BY 4.0 (GSI / NYU)",
                "service_url": "https://gsi.geodata.gov.ie/server/rest/services/Lidar/IE_GSI_LiDAR_Coverage_NYU_Dublin_IE26_ITM/FeatureServer",
            },
        ],
        "opw_2m_ndsm_validation": {
            "validated_buildings_count": n_opw,
            "authority_breakdown": authority_counts,
            "model_mae_m": round(float(np.mean(model_errs)), 2) if n_opw else None,
            "model_median_ae_m": round(float(np.median(model_errs)), 2) if n_opw else None,
            "model_rmse_m": round(float(math.sqrt(np.mean(np.square(model_errs)))), 2) if n_opw else None,
            "model_within_3m_count": model_within_3m,
            "model_within_3m_pct": round(model_within_3m / max(n_opw, 1) * 100.0, 1),
            "untagged_osm_default_mae_m": round(float(np.mean(osm_raw_errs)), 2) if n_opw else None,
            "untagged_osm_default_rmse_m": round(float(math.sqrt(np.mean(np.square(osm_raw_errs)))), 2) if n_opw else None,
            "untagged_osm_within_3m_pct": round(osm_within_3m / max(n_opw, 1) * 100.0, 1),
        },
        "nyu_1m_central_dublin_validation": {
            "validated_buildings_count": n_nyu,
            "model_mae_m": round(float(np.mean(nyu_errs)), 2) if n_nyu else None,
            "model_median_ae_m": round(float(np.median(nyu_errs)), 2) if n_nyu else None,
            "model_rmse_m": round(float(math.sqrt(np.mean(np.square(nyu_errs)))), 2) if n_nyu else None,
            "model_within_3m_count": nyu_within_3m,
            "model_within_3m_pct": round(nyu_within_3m / max(n_nyu, 1) * 100.0, 1),
        },
        "landmark_checks": landmark_checks,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("Saved:", OUT_JSON)
    print("OPW 2m DSM-DTM Summary:", json.dumps(report["opw_2m_ndsm_validation"], indent=2))
    print("NYU 1m Central Dublin Summary:", json.dumps(report["nyu_1m_central_dublin_validation"], indent=2))
    print("Landmarks:")
    for lm in landmark_checks:
        print(f"  {lm['name'][:36]:<36} | mod={lm['model_height_m']} | opw={lm['opw_lidar']} | nyu={lm['nyu_1m_lidar']}")


if __name__ == "__main__":
    main()
