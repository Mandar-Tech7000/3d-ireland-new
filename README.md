# Whole Dublin 3D Cadastre & Urban Digital Twin

> **ISO 19152 (LADM) 3D Cadastral Digital Twin & Subterranean Infrastructure Platform for Whole County Dublin, Ireland**  
> EPSG:2157 (Irish Transverse Mercator) &bull; EPSG:4326 (WGS84) &bull; Ordnance Datum Malin Head (`OD Malin`)

---

## Overview

This platform extends 2D building footprints and administrative boundaries across **all four Dublin local authorities** (**Dublin City Council**, **Fingal County Council**, **South Dublin County Council**, and **Dún Laoghaire-Rathdown County Council**) into an interactive 3D volumetric property and subsurface infrastructure digital twin built with **FastAPI**, **MapLibre GL**, **Three.js**, and **SQLite R-tree** spatial indexing.

### Dataset Scale (Whole County Dublin)
* **55,521** curated Whole Dublin structures (`data/raw/dublin_buildings.geojson`) + **601,875** additional OpenStreetMap footprints (`data/processed/osm_buildings.sqlite`) = **657,396 indexed buildings**
* **282,304** ISO 19152 LADM 3D strata property units with 24-character Irish 3D-VPIDs (`IE-{EircodePrefix}-...`)
* **9,623** Whole Dublin roads, M50/national corridors, DART, and Luas Red/Green rail alignments (`data/raw/dublin_roads.geojson`)
* **16,484** subterranean multi-utility features across Port Tunnel, MetroLink, water supply, drainage, ESB power, Gas Networks Ireland, and telecom corridors (`data/raw/dublin_utilities.geojson`)
* **9** macro waterways & **14** regional parks layered alongside **7** official Irish council/NTA `data.gov.ie` GeoJSON layers

---

## Key Features

* **Whole-Dublin Interactive 3D Map & District Navigation:** Covers Dublin City Centre, Docklands, Airport/Swords, Blanchardstown, Tallaght, Clondalkin, Lucan, Dundrum/Sandyford, and Dún Laoghaire with vector-tile + GeoJSON highlighting and coordinate-grounded point-click lookup (`/api/osm/building-at-point`).
* **Typology-Accurate 3D Architectural Twin (Three.js):** Generates distinct 3D building twins by typology (`single_dwelling` pitched/hipped masonry homes with chimneys, `outbuilding` garages/sheds/greenhouses, `industrial` portal warehouses with skylights, `civic` stone heritage/public buildings, and multi-storey `apartments`/`commercial` towers with true polygon courtyard holes via Sutherland-Hodgman floor slicing).
* **3D Cadastral Legal Envelope & Encroachment Audit:** Renders the 3D parcel boundary column around each structure, flags urban cantilever/height/subsurface corridor conflicts (`Planning and Development Act 2000`), and generates statutory PDF property deeds and notices via `reportlab`.
* **Subterranean Infrastructure Mode:** Oblique underground view separating water, drainage, gas, ESB high-voltage, fiber telecom, Dublin Port Tunnel, and MetroLink chambers.
* **Live Whole Dublin Dataset Comparison Modal:** Compares raw OpenStreetMap attribute completeness against the curated 3D cadastre and empirical **GSI LiDAR (`DSM - DTM`)** validation benchmarks.

---

## Data Accuracy & Official Irish Sources

Official open datasets staged in [`data/sourced/`](data/sourced/README.md):
* **Geological Survey Ireland (GSI) & OPW (`CC BY 4.0`):** `8` `OPW_NASC` `2 m` `DSM + DTM` tiles and `4` `NYU` `1 m` Central Dublin `DSM` tiles (`±30 mm` RMS error).
* **National Transport Authority & Dublin Local Authorities (`data.gov.ie`, `CC BY 4.0`):** NTA Active Travel Cycle Network (`4,410`), DLR Roads Schedule (`3,518`), DLR Main Parks (`15`), SDCC Parks (`84`), DCC Parks 2016 (`566`), Fingal Parks 2023 (`52`), and DCC Telecoms Underground Ducts (`58`).
* **OpenStreetMap (`ODbL 1.0`):** Building geometries and mapped street tags via Overpass API.

### Empirical Validation Summary
1. **GSI LiDAR (`nDSM = DSM - DTM`) Audit ([`scripts/validate_gsi_lidar_heights.py`](scripts/validate_gsi_lidar_heights.py) &rarr; [`data/processed/gsi_lidar_validation.json`](data/processed/gsi_lidar_validation.json)):**
   * **14,339** Dublin buildings measured across all four local authorities (`DCC 10,283`, `Fingal 2,430`, `SDCC 1,613`, `DLR 13`)
   * **Median Absolute Error:** `1.37 m` &bull; **MAE:** `2.65 m` (vs. `3.47 m` untagged OSM baseline) &bull; **RMSE:** `4.36 m` &bull; **Within ±3.0 m:** `69.4%` (`9,955 / 14,339`)
2. **Attribute Completeness (Raw `601,875` OSM SQLite vs. `55,521` Curated Model):**
   * Building Height (`Z` / OD Malin): `0.19%` &rarr; `100.0%`
   * Storeys / Levels: `31.18%` &rarr; `100.0%`
   * Street / Corridor Address: `54.78%` &rarr; `100.0%`
   * Eircode Routing Key: `0.43%` &rarr; `100.0%`
   * 3D Cadastral Folio & LADM 3D-VPID: `0.00%` &rarr; `100.0%`

> **Academic Transparency Note:** Licensed **Tailte Éireann** Land Registry folios/PRIME2 footprints and restricted utility-authority buried pipe `Z` depths are not freely available as open public data in Ireland. Legal folios, `ANONYMIZED DEMO RECORD` titleholders, and citywide utility depths are modeled ISO 19152 LADM demonstration records layered onto real OSM/council geometries.

---

## Quickstart (Local Development)

### 1. Install Dependencies
```powershell
# Runtime / API dependencies (used by FastAPI & Vercel)
pip install -r requirements.txt

# Optional: heavy offline GIS/raster ETL dependencies (geopandas, fiona, osmnx, etc.)
pip install -r requirements-offline.txt
```

### 2. Optional Local Data Index & Validation Scripts
```powershell
# Rebuild data/processed/osm_buildings.sqlite (601,875 OSM footprints, excluded from Git >100 MB limit)
python scripts/build_osm_building_index.py

# Re-run GSI LiDAR DSM-DTM height validation
python scripts/validate_gsi_lidar_heights.py

# Verify frontend Babel JSX syntax
python scripts/verify_index_syntax.py
```

### 3. Run the Application
```powershell
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
* **3D Dashboard:** http://localhost:8000
* **Interactive API Docs (Swagger):** http://localhost:8000/docs
* **Health Check:** http://localhost:8000/api/v1/health

---

## Key API Endpoints

| Endpoint | Description |
|---|---|
| `GET /api/buildings`, `/api/roads`, `/api/utilities`, `/api/parks`, `/api/water` | Whole Dublin GeoJSON spatial layers |
| `GET /api/osm/building-at-point` | Exact polygon + proximity-guarded coordinate lookup across SQLite & curated index |
| `POST /api/building/cadastre` & `GET /api/building/{spatial_id}/cadastre` | Full ISO 19152 LADM 3D building/wing/floor/unit hierarchy & encroachment audit |
| `GET /api/building/{spatial_id}/document` | Tailte Éireann-style 3D Volumetric Property Ownership Certificate PDF |
| `GET /api/building/{spatial_id}/encroachment/{enc_id}/notice` | Statutory Section 154/157 3D Encroachment Notice PDF |
| `GET /api/analytics/dataset-comparison` | Live Whole Dublin OSM completeness & GSI LiDAR accuracy benchmark JSON |
| `GET /api/download/dataset` | Portable dataset archive (`docs/dublin_cadastre_datasets.zip`) |

---

## Vercel Deployment

The repository includes a slim runtime split (`requirements.txt` + `requirements-offline.txt`), [`api/index.py`](api/index.py), [`vercel.json`](vercel.json), and [`.vercelignore`](.vercelignore) routing large GeoJSON layers cleanly via `@vercel/static`:

```powershell
npm install -g vercel
vercel login
vercel --prod
```

*(Note: Because `osm_buildings.sqlite` is `357.28 MB` and gitignored, full 601k R-tree lookups work locally or on container hosts like Render/Railway; serverless deployments automatically use coordinate fallback + curated layers.)*

---

## Academic Context
MSc in Computing (Data Analytics) Practicum Project — Dublin City University (DCU)  
Authors: **Vaishnavi S. Kale** & **Shrushti S. Kumatkar** &bull; Supervisor: **Gerard Marks**
