"""Rebuild dataset ZIPs: lightweight docs/dublin_cadastre_datasets.zip and full docs/Dublin_3D_Cadastre_Complete_Submission.zip."""

import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_ZIP = ROOT / "docs" / "dublin_cadastre_datasets.zip"
FULL_ZIP = ROOT / "docs" / "Dublin_3D_Cadastre_Complete_Submission.zip"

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

CODE_ROOT_FILES = [
    "README.md",
    "requirements.txt",
    "requirements-offline.txt",
    "vercel.json",
    ".gitignore",
    ".vercelignore",
]


def _add_tree(z: zipfile.ZipFile, folder: Path, skip_names=None):
    skip_names = set(skip_names or ())
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d not in skip_names]
        for fn in filenames:
            if fn in skip_names or fn.endswith((".pyc", ".pyo", ".bak", ".tmp")):
                continue
            p = Path(dirpath) / fn
            z.write(p, arcname=p.relative_to(ROOT).as_posix())


def build_datasets_zip():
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
    print(f"Rebuilt {OUT_ZIP.name}: {OUT_ZIP.stat().st_size / 1024 / 1024:.2f} MB")


def build_complete_submission_zip():
    FULL_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(FULL_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for fn in CODE_ROOT_FILES:
            p = ROOT / fn
            if p.exists():
                z.write(p, arcname=fn)
        for folder in ("api", "backend", "frontend", "scripts"):
            d = ROOT / folder
            if d.exists():
                _add_tree(z, d, skip_names={"__pycache__", ".pytest_cache"})
        for fn in ("MSc_Practicum_Approval_Form_Completed.docx", "MSc_Practicum_Approval_Form.docx", "Practicum_Approval_Form.md"):
            p = ROOT / "docs" / fn
            if p.exists():
                z.write(p, arcname=f"docs/{fn}")
        for fn in RAW_FILES:
            p = ROOT / "data" / "raw" / fn
            if p.exists():
                z.write(p, arcname=f"data/raw/{fn}")
        for fn in SOURCED_FILES + ["README.md"]:
            p = ROOT / "data" / "sourced" / fn
            if p.exists():
                z.write(p, arcname=f"data/sourced/{fn}")
        lidar_dir = ROOT / "data" / "sourced" / "gsi_lidar"
        if lidar_dir.exists():
            for p in sorted(lidar_dir.rglob("*")):
                if p.is_file() and p.suffix.lower() != ".zip" and p.name != "Thumbs.db":
                    z.write(p, arcname=p.relative_to(ROOT).as_posix())
        for fn in ("osm_buildings.sqlite", "gsi_lidar_validation.json", "dublin_cadastre.db"):
            p = ROOT / "data" / "processed" / fn
            if p.exists():
                z.write(p, arcname=f"data/processed/{fn}")
    print(f"Rebuilt {FULL_ZIP.name}: {FULL_ZIP.stat().st_size / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    build_datasets_zip()
    build_complete_submission_zip()
