from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db
from models.weather import WeatherData
from models.user import User
from utils.security import get_current_active_user

router = APIRouter()

class WeatherCreate(BaseModel):
    poi_id: int
    temperature_celsius: float
    humidity_percent: float
    rainfall_mm: float
    wind_speed_kmh: float
    forecast_date: datetime

class WeatherResponse(BaseModel):
    id: int
    poi_id: int
    temperature_celsius: float
    humidity_percent: float
    rainfall_mm: float
    wind_speed_kmh: float
    forecast_date: datetime
    
    class Config:
        from_attributes = True

@router.post("/", response_model=WeatherResponse, status_code=201)
async def create_weather(
    weather: WeatherCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_weather = WeatherData(**weather.dict())
    db.add(db_weather)
    db.commit()
    db.refresh(db_weather)
    return db_weather

@router.get("/{poi_id}", response_model=List[WeatherResponse])
async def get_weather_forecast(poi_id: int, days: int = 7, db: Session = Depends(get_db)):
    weather_data = db.query(WeatherData).filter(
        WeatherData.poi_id == poi_id,
        WeatherData.forecast_date >= datetime.utcnow()
    ).order_by(WeatherData.forecast_date).limit(days).all()
    return weather_data
