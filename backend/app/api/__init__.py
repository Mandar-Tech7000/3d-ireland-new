from backend.app.api.parcels import router as parcels_router
from backend.app.api.units import router as units_router
from backend.app.api.audit import router as audit_router
from backend.app.api.analytics import router as analytics_router
from backend.app.api.solar import router as solar_router

__all__ = [
    "parcels_router",
    "units_router",
    "audit_router",
    "analytics_router",
    "solar_router"
]
