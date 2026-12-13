"""Rebuild docs/dublin_cadastre_datasets.zip with current Whole Dublin layers, sourced GIS files, and GSI LiDAR validation."""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_ZIP = ROOT / "docs" / "dublin_cadastre_datasets.zip"

RAW_FILES = [
    "dublin_buildings.geojson",
    "dublin_utilities.geojson",
    "dublin_roads.geojson",
    "dublin_water.geojson",
    "dublin_parks.geojson",
    "dublin_cadastral_parcels.geojson",
    "dublin_subsurface.geojson",
    "dublin_flood.geojson",
    "dublin_planning.geojson",
]

SOURCED_FILES = [
    "nta_cycle_infrastructure_2025.geojson",
    "dlr_roads.geojson",
    "dlr_main_parks.geojson",
    "sdcc_parks.geojson",
    "dcc_parks_2016.geojson",
    "fingal_parks_2023.geojson",
    "dcc_telecom_ducts_indicative.geojson",
]


def main():
    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for fn in RAW_FILES:
            p = ROOT / "data" / "raw" / fn
            if p.exists():
                z.write(p, arcname=fn)
        for fn in SOURCED_FILES:
            p = ROOT / "data" / "sourced" / fn
            if p.exists():
                z.write(p, arcname=fn)
        lidar_json = ROOT / "data" / "processed" / "gsi_lidar_validation.json"
        if lidar_json.exists():
            z.write(lidar_json, arcname="gsi_lidar_validation.json")
        manifest = ROOT / "data" / "sourced" / "README.md"
        if manifest.exists():
            z.write(manifest, arcname="DATASET_METADATA_AND_SOURCES.md")

    print(f"Rebuilt {OUT_ZIP} ({OUT_ZIP.stat().st_size / 1024 / 1024:.2f} MB):")
    with zipfile.ZipFile(OUT_ZIP, "r") as z:
        for info in z.infolist():
            print(f"  {info.file_size / 1024 / 1024:6.2f} MB -> {info.filename}")


if __name__ == "__main__":
    main()
