# Sourced Dublin GIS Data & Dataset Manifest

This folder contains open public datasets downloaded from Irish Government portals (`data.gov.ie`, Geological Survey Ireland, Office of Public Works, NTA, Local Authorities) and OpenStreetMap (`ODbL 1.0`), kept separate from synthesized/curated Whole Dublin cadastre files in `data/raw/`.

---

## 1. Official Government & Open Datasets Included

| File / Layer | Publisher & Source URL | Coverage & Limits |
| --- | --- | --- |
| `nta_cycle_infrastructure_2025.geojson` | [NTA Active Travel Cycle Network](https://data.gov.ie/dataset/nta-active-travel-cycle-network-dublin) | Greater Dublin Area; 4,410 line features; CC BY 4.0. |
| `dlr_roads.geojson` | [DLR Roads and Streets Schedule](https://data.gov.ie/dataset/dlr-roads-schedule) | Dún Laoghaire-Rathdown; 3,518 road segments; CC BY 4.0. |
| `dlr_main_parks.geojson` | [Main Parks DLR](https://data.gov.ie/dataset/main-parks-dlr) | Dún Laoghaire-Rathdown; 15 park polygons; CC BY 4.0. |
| `sdcc_parks.geojson` | [South Dublin County Council Parks](https://data.gov.ie/dataset/parks-sdcc1) | South Dublin; 84 park polygons; CC BY 4.0. |
| `dcc_parks_2016.geojson` | [DCC Parks and Open Spaces](https://data.gov.ie/dataset/parks-and-open-spaces-dcc) | Dublin City; 566 multipolygons (mapped 2016); CC BY 4.0. |
| `fingal_parks_2023.geojson` | [Fingal Local/National Parks & Playgrounds](https://data.gov.ie/dataset/local-national-parks-and-play-grounds-fcc-20232) | Fingal; 52 POI points; CC BY 4.0. |
| `dcc_telecom_ducts_indicative.geojson` | [DCC Telecoms Underground Infrastructure](https://data.gov.ie/dataset/telecoms-underground-infrastructure-dcc) | Dublin City & Docklands; 58 indicative routes (no depth/Z data); CC BY 4.0. |
| `gsi_lidar_validation.json` | Computed from GSI/OPW `OPW_NASC` (8 × 2m DSM+DTM tiles) & GSI/NYU (4 × 1m DSM tiles, `±30mm` RMS) | Empirical `nDSM = DSM - DTM` validation over `14,339` Dublin buildings (`Median AE = 1.37 m`, `MAE = 2.65 m`, `RMSE = 4.36 m`, `69.4%` within `±3.0 m`); CC BY 4.0. |

### Downloaded GSI Official LiDAR Tiles (Stored Locally Under `data/sourced/gsi_lidar/`)
Raw multi-megabyte GeoTIFF rasters are excluded from GitHub/`dublin_cadastre_datasets.zip` to keep download sizes compact, and can be re-fetched & re-validated anytime with `python scripts/validate_gsi_lidar_heights.py`:
- **GSI / OPW NASC 2m DSM & DTM pairs (8 tiles, CC BY 4.0):** `OPW_3083` (Blanchardstown), `OPW_3124` (Tallaght), `OPW_3206` (Four Courts / West City), `OPW_3229` (Dublin Airport), `OPW_3233` (O'Connell St / IFSC / 3Arena / Croke Park), `OPW_3234` (Grand Canal Dock / Aviva), `OPW_3237` (Dundrum / Sandyford), `OPW_3335` (Dún Laoghaire) — `https://gsi.geodata.gov.ie/server/rest/services/Lidar/IE_GSI_LiDAR_Coverage_OPW_NASC_IE26_ITM/FeatureServer`
- **GSI / NYU Central Dublin 1m DSM (4 tiles, `±30mm` RMS, 26 March 2015, CC BY 4.0):** `NYU_30795`, `NYU_30796`, `NYU_31019`, `NYU_31020` — `https://gsi.geodata.gov.ie/server/rest/services/Lidar/IE_GSI_LiDAR_Coverage_NYU_Dublin_IE26_ITM/FeatureServer`

---

## 2. OpenStreetMap Spatial Index (Distributed Separately Due to File Size)
- `data/sourced/osm_building_ways_dublin_region.json` (`417 MB`) and `data/sourced/osm_buildings_dublin_region.geojson` (`238 MB`, `631,631` features via Overpass API, `ODbL 1.0`).
- `data/processed/osm_buildings.sqlite` (`357.28 MB`, `601,875` additional non-overlapping footprints built by `scripts/build_osm_building_index.py`).
- **Note:** Because `osm_buildings.sqlite` (`357.28 MB`) exceeds GitHub's `100 MB` file limit and keeps `dublin_cadastre_datasets.zip` lightweight, it is **not embedded inside `dublin_cadastre_datasets.zip`**. Rebuild locally via:
  ```powershell
  python scripts/build_osm_building_index.py
  ```

---

## 3. Contents Inside `docs/dublin_cadastre_datasets.zip`
The downloadable ZIP bundle contains:
- Whole Dublin curated layers (`dublin_buildings.geojson` [`55,521` buildings], `dublin_roads.geojson` [`9,623` features], `dublin_utilities.geojson` [`16,484` features], `dublin_water.geojson`, `dublin_parks.geojson`, `dublin_cadastral_parcels.geojson`, `dublin_subsurface.geojson`, `dublin_flood.geojson`, `dublin_planning.geojson`)
- All 7 council/NTA GeoJSONs (`nta_cycle_infrastructure_2025.geojson`, `dlr_roads.geojson`, `dlr_main_parks.geojson`, `sdcc_parks.geojson`, `dcc_parks_2016.geojson`, `fingal_parks_2023.geojson`, `dcc_telecom_ducts_indicative.geojson`)
- `gsi_lidar_validation.json` (empirical `DSM - DTM` benchmark results across `14,339` buildings)
- `DATASET_METADATA_AND_SOURCES.md` (this manifest)

---

## 4. Open-Data Limitations in Ireland (Academic Transparency Note)
The following datasets are **not available as free open public downloads** and must not be represented as surveyed state cadastre records:
1. **Tailte Éireann Legal Property Boundaries & Folios / PRIME2 Reference Footprints:** Commercial/licensed national datasets. All `DN*F` folio numbers, 3D-VPIDs, `ANONYMIZED DEMO RECORD` titleholders, and `dublin_cadastral_parcels.geojson` parcels in this project are synthetic ISO 19152 LADM demonstration records layered onto OpenStreetMap building polygons.
2. **Actual Subsurface Utility Depths:** Uisce Éireann, ESB Networks, and Gas Networks Ireland do not publish buried pipe coordinates or Z depths openly. `dublin_utilities.geojson` represents modeled multi-utility corridors aligned along real Dublin roads (`DCC` telecom ducts excepted as indicative routes without Z).
