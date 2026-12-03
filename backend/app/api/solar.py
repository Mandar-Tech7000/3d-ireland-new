import math
from fastapi import APIRouter, Query

router = APIRouter(prefix="/api/v1/solar", tags=["Dublin Solar & Shadow Analysis"])

@router.get("/position")
def get_solar_position(
    hour: float = Query(14.0, ge=6.0, le=21.0),
    day_of_year: int = Query(172, ge=1, le=365)
):
    lat_rad = math.radians(53.35)
    declination = math.radians(23.45 * math.sin(math.radians((360 / 365) * (day_of_year - 81))))
    hour_angle = math.radians((hour - 12.0) * 15.0)
    
    sin_elev = (math.sin(lat_rad) * math.sin(declination) +
                math.cos(lat_rad) * math.cos(declination) * math.cos(hour_angle))
    sin_elev = max(-1.0, min(1.0, sin_elev))
    elev_rad = math.asin(sin_elev)
    elevation_deg = math.degrees(elev_rad)
    
    cos_azimuth = (math.sin(declination) * math.cos(lat_rad) -
                   math.cos(declination) * math.sin(lat_rad) * math.cos(hour_angle)) / max(1e-6, math.cos(elev_rad))
    cos_azimuth = max(-1.0, min(1.0, cos_azimuth))
    azimuth_deg = math.degrees(math.acos(cos_azimuth))
    if hour > 12.0:
        azimuth_deg = 360.0 - azimuth_deg
        
    shadow_multiplier = 1.0 / max(0.1, math.tan(elev_rad)) if elevation_deg > 0 else 0.0

    return {
        "location": "Dublin Docklands, Ireland (53.35° N, -6.24° W)",
        "hour": hour,
        "day_of_year": day_of_year,
        "solar_elevation_deg": round(elevation_deg, 2),
        "solar_azimuth_deg": round(azimuth_deg, 2),
        "sun_is_above_horizon": elevation_deg > 0,
        "shadow_length_multiplier": round(shadow_multiplier, 3),
        "light_vector": [
            round(math.sin(math.radians(azimuth_deg)), 3),
            round(math.cos(math.radians(azimuth_deg)), 3),
            round(math.sin(elev_rad), 3)
        ]
    }
