from sqlalchemy import Column, Integer, Float, DateTime
from sqlalchemy.sql import func
from .database import Base

class WeatherData(Base):
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    poi_id = Column(Integer, nullable=False, index=True)
    temperature_celsius = Column(Float)
    humidity_percent = Column(Float)
    rainfall_mm = Column(Float)
    wind_speed_kmh = Column(Float)
    forecast_date = Column(DateTime(timezone=True), nullable=False, index=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())