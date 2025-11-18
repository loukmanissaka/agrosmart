from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from .database import Base

class POI(Base):
    __tablename__ = "pois"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    type = Column(String(50), nullable=False, index=True)
    description = Column(Text)
    region = Column(String(100), nullable=False, index=True)
    country = Column(String(50), default="Senegal")
    location = Column(Geometry('POINT', srid=4326))
    surface_hectares = Column(Float)
    production_tonnes = Column(Float)
    members_count = Column(Integer)
    capacity_tonnes = Column(Float)
    owner_id = Column(Integer)
    created_by = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_verified = Column(Boolean, default=False)
    osm_id = Column(String(50))
    external_ref = Column(String(100))
