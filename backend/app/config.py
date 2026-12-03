import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Dublin 3D Cadastre & Volumetric Property Engine"
    VERSION: str = "2.0.0"
    DEFAULT_CRS: str = "EPSG:4326"
    IRISH_METRIC_CRS: str = "EPSG:2157"
    DUBLIN_DOCKLANDS_BBOX: list = [53.3380, -6.2580, 53.3560, -6.2220]
    MEAN_SEA_LEVEL_ELEVATION_OD_MALIN: float = 4.2
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///data/processed/dublin_cadastre.db")

settings = Settings()
