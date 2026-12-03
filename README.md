# Dublin 3D Cadastre & Volumetric Property Engine

> **ISO 19152 (LADM) Compliant 3D Cadastral Digital Twin & Subterranean Strata Mapping Platform for Dublin City & Docklands, Ireland**  
> Tailte Éireann (Irish Land Registry) • Dublin City Council (DCC) • Docklands SDZ Strategic Framework

## Overview
Extends 2D Tailte Éireann Land Registry folios into 3D volumetric parcels (X, Y, Z) complying with ISO 19152 (LADM), covering above-ground multi-level units, surface cadastral folios, and subterranean infrastructure (Dublin Port Tunnel, MetroLink alignment, underground parking).

## Quickstart
1. Install dependencies: `pip install -r requirements.txt`
2. Generate datasets: `python scripts/build_dublin_cadastre_data.py`
3. Launch engine: `python -m uvicorn backend.app.main:app --reload --port 8000`
4. Access dashboard: `http://localhost:8000`
