from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from .database import Base

class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    start_poi_id = Column(Integer, nullable=False)
    end_poi_id = Column(Integer, nullable=False)
    geometry = Column(Geometry('LINESTRING', srid=4326))
    distance_km = Column(Float)
    duration_minutes = Column(Float)
    road_quality = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(Integer)