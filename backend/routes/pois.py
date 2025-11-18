from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel
from geoalchemy2.elements import WKTElement
from geoalchemy2.functions import ST_X, ST_Y, ST_Distance, ST_MakePoint

from models.database import get_db
from models.poi import POI
from models.user import User
from utils.security import get_current_active_user

router = APIRouter(prefix="/api/pois", tags=["pois"])
class POICreate(BaseModel):
    name: str
    type: str
    description: str = None
    region: str
    country: str = "Senegal"
    latitude: float
    longitude: float
    surface_hectares: float = None
    production_tonnes: float = None
    members_count: int = None
    capacity_tonnes: float = None

class POIResponse(BaseModel):
    id: int
    name: str
    type: str
    description: str = None
    region: str
    country: str
    latitude: float
    longitude: float
    surface_hectares: float = None
    production_tonnes: float = None
    members_count: int = None
    capacity_tonnes: float = None
    is_verified: bool
    
    class Config:
        from_attributes = True

@router.post("", response_model=POIResponse, status_code=201)
async def create_poi(
    poi: POICreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_poi = POI(
        name=poi.name,
        type=poi.type,
        description=poi.description,
        region=poi.region,
        country=poi.country,
        location=WKTElement(f'POINT({poi.longitude} {poi.latitude})', srid=4326),
        surface_hectares=poi.surface_hectares,
        production_tonnes=poi.production_tonnes,
        members_count=poi.members_count,
        capacity_tonnes=poi.capacity_tonnes,
        created_by=current_user.id
    )
    db.add(db_poi)
    db.commit()
    db.refresh(db_poi)
    
    return POIResponse(
        id=db_poi.id,
        name=db_poi.name,
        type=db_poi.type,
        description=db_poi.description,
        region=db_poi.region,
        country=db_poi.country,
        latitude=poi.latitude,
        longitude=poi.longitude,
        surface_hectares=db_poi.surface_hectares,
        production_tonnes=db_poi.production_tonnes,
        members_count=db_poi.members_count,
        capacity_tonnes=db_poi.capacity_tonnes,
        is_verified=db_poi.is_verified
    )

@router.get("", response_model=List[POIResponse])
async def list_pois(
    skip: int = 0,
    limit: int = 100,
    type: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(
        POI,
        ST_Y(POI.location).label('latitude'),
        ST_X(POI.location).label('longitude')
    )
    
    if type:
        query = query.filter(POI.type == type)
    if region:
        query = query.filter(POI.region == region)
    if search:
        query = query.filter(POI.name.ilike(f"%{search}%"))
    
    results = query.offset(skip).limit(limit).all()
    
    return [
        POIResponse(
            id=poi.id,
            name=poi.name,
            type=poi.type,
            description=poi.description,
            region=poi.region,
            country=poi.country,
            latitude=lat,
            longitude=lon,
            surface_hectares=poi.surface_hectares,
            production_tonnes=poi.production_tonnes,
            members_count=poi.members_count,
            capacity_tonnes=poi.capacity_tonnes,
            is_verified=poi.is_verified
        )
        for poi, lat, lon in results
    ]

@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    total_pois = db.query(func.count(POI.id)).scalar()
    by_type = dict(db.query(POI.type, func.count(POI.id)).group_by(POI.type).all())
    by_region = dict(db.query(POI.region, func.count(POI.id)).group_by(POI.region).all())
    total_production = db.query(func.sum(POI.production_tonnes)).scalar() or 0
    
    return {
        "total_pois": total_pois,
        "by_type": by_type,
        "by_region": by_region,
        "total_production_tonnes": float(total_production)
    }
