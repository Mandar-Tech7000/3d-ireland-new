from sqlalchemy import Column, String, Float, DateTime, Integer
from sqlalchemy.sql import func
from backend.app.database import Base

class SpatialSource(Base):
    __tablename__ = "spatial_sources"

    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(100), nullable=False)
    provenance_type = Column(String(50), nullable=False)
    acquisition_date = Column(DateTime, default=func.now())
    accuracy_meters = Column(Float, default=0.25)
    license = Column(String(100), default="Tailte Éireann Open Data / CC-BY-4.0")
