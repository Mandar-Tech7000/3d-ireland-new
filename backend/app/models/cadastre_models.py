from sqlalchemy import Column, String, Float, Integer, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base

class IrishCadastralFolio(Base):
    __tablename__ = "irish_cadastral_folios"

    folio_id = Column(String(50), primary_key=True, index=True)
    county = Column(String(50), default="Dublin")
    routing_key = Column(String(10), default="D02")
    tenure = Column(String(50), default="Freehold")
    centroid_lat = Column(Float, nullable=False)
    centroid_lon = Column(Float, nullable=False)
    area_sqm = Column(Float, nullable=False)
    geometry_geojson = Column(JSON, nullable=False)

    buildings = relationship("DublinBuilding", back_populates="folio")

class DublinBuilding(Base):
    __tablename__ = "dublin_buildings"

    building_id = Column(String(50), primary_key=True, index=True)
    folio_id = Column(String(50), ForeignKey("irish_cadastral_folios.folio_id"))
    name = Column(String(150), default="Dublin Urban Parcel")
    eircode = Column(String(20), default="D02 X000")
    building_type = Column(String(50), default="commercial")
    levels = Column(Integer, default=1)
    total_height_m = Column(Float, default=3.4)
    plinth_elevation_m = Column(Float, default=4.2)
    subsurface_levels = Column(Integer, default=0)
    provenance = Column(String(50), default="TAILTE_EIREANN_OFFICIAL_SURVEY")
    geometry_footprint = Column(JSON, nullable=False)

    folio = relationship("IrishCadastralFolio", back_populates="buildings")
    property_units = relationship("VolumetricPropertyUnit3D", back_populates="building")

class VolumetricPropertyUnit3D(Base):
    __tablename__ = "volumetric_property_units_3d"

    vpid_3d = Column(String(40), primary_key=True, index=True)
    building_id = Column(String(50), ForeignKey("dublin_buildings.building_id"))
    folio_id = Column(String(50), nullable=True)
    unit_id = Column(String(30), nullable=False)
    floor_number = Column(Integer, nullable=False)
    tier = Column(String(5), default="A")
    use_type = Column(String(50), default="Office / Commercial")
    z_min_od_malin = Column(Float, nullable=False)
    z_max_od_malin = Column(Float, nullable=False)
    floor_height_m = Column(Float, nullable=False)
    floor_area_sqm = Column(Float, nullable=False)
    volume_m3 = Column(Float, nullable=False)
    lpt_band = Column(String(20), default="Band 4 (€350k - €400k)")
    registered_tenure = Column(String(50), default="Long Leasehold (999 yrs)")
    bbox_json = Column(JSON, nullable=False)
    coordinates_3d = Column(JSON, nullable=False)
    validity_status = Column(String(30), default="VALID")

    building = relationship("DublinBuilding", back_populates="property_units")

class SubsurfaceInfrastructure3D(Base):
    __tablename__ = "subsurface_infrastructure_3d"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    infrastructure_type = Column(String(80), nullable=False)
    tier = Column(String(30), default="UNDERGROUND_INFRASTRUCTURE")
    depth_range = Column(String(60), nullable=False)
    diameter_m = Column(Float, default=10.0)
    provenance = Column(String(80), default="TRANSPORT_INFRASTRUCTURE_IRELAND")
    status = Column(String(50), default="OPERATIONAL")
    geometry_geojson = Column(JSON, nullable=False)

class TopologyAuditLog(Base):
    __tablename__ = "topology_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    error_type = Column(String(80), nullable=False)
    severity = Column(String(20), default="CRITICAL")
    affected_ids = Column(JSON, nullable=False)
    details = Column(Text, nullable=False)
