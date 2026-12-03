import argparse
import json
import math
import re
import sqlite3
from decimal import Decimal
from pathlib import Path
from typing import Any

import ijson


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = BASE_DIR / "data" / "sourced" / "osm_buildings_dublin_region.geojson"
DEFAULT_EXISTING = BASE_DIR / "data" / "raw" / "dublin_buildings.geojson"
DEFAULT_INDEX = BASE_DIR / "data" / "processed" / "osm_buildings.sqlite"
OSM_ID_PATTERN = re.compile(r"^(?:way|relation)/(\d+)$")
HEIGHT_PATTERN = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(m|metres?|meters?|ft|feet|')?\s*$", re.IGNORECASE)


def _number(value: Any) -> float | None:
    if value is None:
        return None
    match = re.match(r"^\s*(\d+(?:\.\d+)?)", str(value))
    if not match:
        return None
    result = float(match.group(1))
    return result if math.isfinite(result) and result > 0 else None


def _height_metres(tags: dict[str, Any]) -> tuple[float, str]:
    raw_height = tags.get("height")
    if raw_height:
        match = HEIGHT_PATTERN.match(str(raw_height))
        if match:
            height = float(match.group(1))
            unit = (match.group(2) or "m").lower()
            if unit in {"ft", "feet", "'"}:
                height *= 0.3048
            if math.isfinite(height) and height > 0:
                return round(height, 2), "OSM height tag (unverified)"

    levels = _number(tags.get("building:levels"))
    if levels:
        return round(min(levels, 35) * 3.2, 2), "Estimated from OSM building:levels"

    building_type = str(tags.get("building", "")).lower()
    if building_type in {"warehouse", "industrial", "hangar", "factory"}:
        return 7.0, "Generic estimate for untagged industrial building"
    return 3.2, "Generic one-storey estimate; no height tag"


def _address(tags: dict[str, Any]) -> str | None:
    full_address = tags.get("addr:full")
    if full_address:
        return str(full_address)
    parts = [
        tags.get("addr:housename") or tags.get("addr:housenumber"),
        tags.get("addr:street"),
        tags.get("addr:suburb"),
        tags.get("addr:city") or tags.get("addr:town"),
        tags.get("addr:postcode"),
    ]
    address = ", ".join(str(part) for part in parts if part)
    return address or None


def _load_existing_osm_ids(path: Path) -> set[int]:
    if not path.exists():
        return set()
    osm_ids: set[int] = set()
    with path.open("rb") as source:
        for feature in ijson.items(source, "features.item"):
            raw_id = (feature.get("properties") or {}).get("osm_id")
            try:
                if raw_id is not None:
                    osm_ids.add(int(raw_id))
            except (TypeError, ValueError):
                continue
    return osm_ids


def build_index(source_path: Path, existing_path: Path, index_path: Path) -> int:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = index_path.with_suffix(index_path.suffix + ".tmp")
    temporary_path.unlink(missing_ok=True)

    existing_osm_ids = _load_existing_osm_ids(existing_path)
    connection = sqlite3.connect(temporary_path)
    connection.execute("PRAGMA journal_mode=OFF")
    connection.execute("PRAGMA synchronous=OFF")
    connection.execute("PRAGMA temp_store=MEMORY")
    connection.executescript(
        """
        CREATE TABLE buildings (
            osm_id INTEGER PRIMARY KEY,
            properties_json TEXT NOT NULL,
            geometry_json TEXT NOT NULL
        );
        CREATE VIRTUAL TABLE building_bounds USING rtree(
            osm_id, min_lon, max_lon, min_lat, max_lat
        );
        """
    )

    inserted = 0
    with source_path.open("rb") as source:
        for feature in ijson.items(source, "features.item"):
            raw_geometry = feature.get("geometry") or {}
            if raw_geometry.get("type") not in {"Polygon", "MultiPolygon"}:
                continue

            def normalize_coordinates(value: Any) -> Any:
                if not isinstance(value, list):
                    return value
                if len(value) >= 2 and all(isinstance(coordinate, (int, float, Decimal)) for coordinate in value[:2]):
                    return [float(value[0]), float(value[1])]
                return [normalize_coordinates(child) for child in value]

            geometry = {
                "type": raw_geometry["type"],
                "coordinates": normalize_coordinates(raw_geometry.get("coordinates", [])),
            }

            tags = feature.get("properties") or {}
            match = OSM_ID_PATTERN.match(str(feature.get("id") or tags.get("id") or ""))
            if not match:
                continue
            osm_id = int(match.group(1))
            if osm_id in existing_osm_ids:
                continue

            coordinates: list[tuple[float, float]] = []

            def collect_points(value: Any) -> None:
                if not isinstance(value, list):
                    return
                if len(value) >= 2 and isinstance(value[0], (int, float)) and isinstance(value[1], (int, float)):
                    coordinates.append((float(value[0]), float(value[1])))
                    return
                for child in value:
                    collect_points(child)

            collect_points(geometry.get("coordinates"))
            if not coordinates:
                continue

            min_lon = min(point[0] for point in coordinates)
            max_lon = max(point[0] for point in coordinates)
            min_lat = min(point[1] for point in coordinates)
            max_lat = max(point[1] for point in coordinates)
            if not all(math.isfinite(value) for value in (min_lon, max_lon, min_lat, max_lat)):
                continue

            render_height, height_source = _height_metres(tags)
            properties = dict(tags)
            properties.update({
                "osm_id": osm_id,
                "source_dataset": "OpenStreetMap",
                "source_license": "ODbL 1.0",
                "address": _address(tags),
                "render_height_m": render_height,
                "height_source": height_source,
            })

            connection.execute(
                "INSERT OR REPLACE INTO buildings VALUES (?, ?, ?)",
                (
                    osm_id,
                    json.dumps(properties, ensure_ascii=False, separators=(",", ":")),
                    json.dumps(geometry, separators=(",", ":")),
                ),
            )
            connection.execute(
                "INSERT OR REPLACE INTO building_bounds VALUES (?, ?, ?, ?, ?)",
                (osm_id, min_lon, max_lon, min_lat, max_lat),
            )
            inserted += 1
            if inserted % 10000 == 0:
                connection.commit()
                print(f"Indexed {inserted:,} additional OSM buildings...", flush=True)

    connection.commit()
    connection.execute("PRAGMA optimize")
    connection.close()
    temporary_path.replace(index_path)
    return inserted


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a viewport-queryable OSM building index.")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--existing", type=Path, default=DEFAULT_EXISTING)
    parser.add_argument("--output", type=Path, default=DEFAULT_INDEX)
    args = parser.parse_args()

    if not args.source.exists():
        raise SystemExit(f"Source GeoJSON not found: {args.source}")

    count = build_index(args.source, args.existing, args.output)
    print(f"Wrote {count:,} additional buildings to {args.output}")


if __name__ == "__main__":
    main()