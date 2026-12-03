# Sourced Dublin GIS Data

This folder contains downloads from public data portals. These files are kept
separate from `data/raw/` because the layers have different coverage, dates,
licences, and accuracy statements. Do not treat a public/open dataset as a
survey guarantee.

## Downloaded

| File | Publisher and source | Coverage and limits |
| --- | --- | --- |
| `nta_cycle_infrastructure_2025.geojson` | [NTA Active Travel Cycle Network](https://data.gov.ie/dataset/nta-active-travel-cycle-network-dublin) | Greater Dublin Area; 4,410 line features; published as 2025 cycle infrastructure; CC BY 4.0. This is cycle infrastructure, not a complete road/transit inventory. |
| `sdcc_parks.geojson` | [South Dublin County Council Parks](https://data.gov.ie/dataset/parks-sdcc1) | South Dublin; 84 park polygons; source metadata last updated 2022-05-31; CC BY 4.0. |
| `dlr_roads.geojson` | [DLR Roads and Streets](https://data.gov.ie/dataset/dlr-roads-schedule) | Dun Laoghaire-Rathdown; 3,518 road segments; updated 2025-09-08, weekly update frequency listed; CC BY 4.0. |
| `dlr_main_parks.geojson` | [Main Parks DLR](https://data.gov.ie/dataset/main-parks-dlr) | Dun Laoghaire-Rathdown; 15 park polygons; updated 2025-06-19; CC BY 4.0. The publisher states it does not cover every local park/open space. |
| `dcc_parks_2016.geojson` | [DCC Parks and Open Spaces](https://data.gov.ie/dataset/parks-and-open-spaces-dcc) | Dublin City; 566 multipolygons; mapped in 2016 and explicitly not updated since; CC BY 4.0. Treat as historical until checked against current imagery/records. |
| `fingal_parks_2023.geojson` | [Fingal Local/National Parks and Play Grounds](https://data.gov.ie/dataset/local-national-parks-and-play-grounds-fcc-20232) | Fingal; 52 Point features, not park boundaries; portal updated 2026-04-18; CC BY 4.0. Suitable as POIs only. |
| `dcc_telecom_ducts_indicative.geojson` | [DCC Telecoms Underground Infrastructure](https://data.gov.ie/dataset/telecoms-underground-infrastructure-dcc) | Dublin City; 58 LineString routes; CC BY 4.0. DCC explicitly says the locations are indicative only; this file contains no depth/elevation data. |
| `osm_building_ways_dublin_region.json` | [OpenStreetMap via Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API) | Greater Dublin bbox aligned to the NTA cycle dataset; downloaded 2026-10-01; 631,631 building-tagged ways returned (631,630 polygons, 1 non-polygon). ODbL 1.0. This does not include building relations or certify completeness. |
| `osm_buildings_dublin_region.geojson` | Converted from the Overpass response using `osmtogeojson` | 631,631 GeoJSON features. OSM way tags retained; geometry is community-mapped, not a measured cadastral survey. |
| `../processed/osm_buildings.sqlite` | Built from the converted OSM GeoJSON by `scripts/build_osm_building_index.py` | 601,875 additional polygon footprints after excluding OSM IDs already in `data/raw/dublin_buildings.geojson`. A SQLite R-tree serves viewport bboxes at `/api/osm/buildings`. |

The live map renders the wider OSM building fabric from [OpenFreeMap/OpenMapTiles](https://openfreemap.org/), which serves vector tiles by viewport. The local SQLite index supplies mapped names/addresses when a tile building is selected. OpenMapTiles exposes `render_height`/`render_min_height`; these are tag-derived estimates, not measured heights. Attribution is displayed through the map controls.

All downloaded files were parsed as GeoJSON. Their measured extents and counts
were checked on 2026-10-01. Preserve the source attribution when rendering or
redistributing these data.

Rebuild the additional-footprint spatial index after replacing/updating the OSM
GeoJSON with:

```powershell
python scripts/build_osm_building_index.py
```

The index's `render_height_m` is based on an OSM `height` tag when present, else
on `building:levels` at 3.2 m per level, else a generic one-storey estimate.
Every height is unverified; inspect `height_source` before using it analytically.

## Available, Partial Sources

- [GSI Open Topographic LiDAR](https://data.gov.ie/dataset/open-topographic-lidar-data) offers DTM/DSM GeoTIFF data referenced to Malin Head datum. Resolution varies by survey. The [NYU Dublin coverage service](https://gsi.geodata.gov.ie/server/rest/services/Lidar/IE_GSI_LiDAR_Coverage_NYU_Dublin_IE26_ITM/FeatureServer/4/query?where=1%3D1%26outFields%3D*%26returnGeometry%3Dfalse%26f%3Dpjson) identifies four 2 km tiles in central Dublin, captured 26 March 2015 at 1 m resolution, reported +/-30 mm RMS error, CC BY 4.0. Download links are in each service record. This is not coverage of the whole map region.
- [Fingal public parks and playgrounds](https://data.gov.ie/dataset/public-parks-play-grounds-fcc1) is another Fingal ArcGIS Hub layer, updated 2025-08-06. Check its actual geometry before treating it as park boundaries; the staged 2023 layer is points only.
- [DCC telecoms underground infrastructure](https://data.gov.ie/dataset/telecoms-underground-infrastructure-dcc) provides city-only ducts and Docklands chambers under CC BY 4.0, but DCC explicitly says assets are indicative only and disclaims positional accuracy/completeness. It has no surveyed depths and does not cover all Dublin authorities.
- [Uisce Eireann Open Data](https://www.water.ie/open-data) lists supply zones, district-metered areas and facility inventories, mostly as spreadsheets. These are not exact mains routes or depth data.
- [Gas Networks Ireland Open Data](https://www.gasnetworks.ie/about/open-data) currently lists national aggregate gas supply/demand datasets, not Dublin pipe geometry.
- [NIAH National Dataset](https://data.gov.ie/dataset/national-inventory-of-architectural-heritage-niah-national-dataset) is a heritage inventory of selected post-1700 structures, not a complete footprint or building-height dataset. Its point locations have documented coordinate limitations.

## Not Available As Verified Open Data

The public sources checked do not provide one complete, authoritative 3D inventory
for every Dublin building, nor full citywide water, wastewater, gas, electricity,
and telecom routes with verified depth/elevation. The current generated utility
records in `data/raw/` must not be interpreted as as-built utility survey data.
Exact utility geometry should only be added from an asset owner's authorized
records or approved safe-digging service response, with its accuracy and date
preserved.

OpenStreetMap can provide broad surface features under ODbL with attribution, but
it is community-maintained and does not certify completeness, building heights,
cadastral folios, Eircodes, or underground utility depths.