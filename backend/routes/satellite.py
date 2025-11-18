
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from pydantic import BaseModel
from models.database import get_db
from models.satellite_data import SatelliteData, SatelliteRequest
from utils.security import get_current_active_user
from models.user import User

router = APIRouter(prefix="/api/satellite")

# Schémas Pydantic
class SatelliteDataResponse(BaseModel):
    id: int
    poi_id: int
    acquisition_date: date
    satellite: str
    ndvi: Optional[float] = None
    evi: Optional[float] = None
    cloud_coverage: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class SatelliteRequestBase(BaseModel):
    poi_id: int
    start_date: date
    end_date: date
    satellite: str = "sentinel-2"

class SatelliteRequestResponse(SatelliteRequestBase):
    id: int
    status: str
    requested_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.get("/data", response_model=List[SatelliteDataResponse])
async def get_satellite_data(
    poi_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer les données satellite"""
    query = db.query(SatelliteData)
    
    if poi_id:
        query = query.filter(SatelliteData.poi_id == poi_id)
    if start_date:
        query = query.filter(SatelliteData.acquisition_date >= start_date)
    if end_date:
        query = query.filter(SatelliteData.acquisition_date <= end_date)
    
    data = query.order_by(SatelliteData.acquisition_date.desc()).offset(skip).limit(limit).all()
    return data

@router.get("/data/{data_id}", response_model=SatelliteDataResponse)
async def get_satellite_data_by_id(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer une donnée satellite par ID"""
    data = db.query(SatelliteData).filter(SatelliteData.id == data_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Donnée satellite non trouvée")
    return data

@router.get("/requests", response_model=List[SatelliteRequestResponse])
async def get_satellite_requests(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer les requêtes satellite"""
    query = db.query(SatelliteRequest)
    if status:
        query = query.filter(SatelliteRequest.status == status)
    requests = query.offset(skip).limit(limit).all()
    return requests

@router.post("/requests", response_model=SatelliteRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_satellite_request(
    request: SatelliteRequestBase,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Créer une nouvelle requête satellite"""
    db_request = SatelliteRequest(
        **request.dict(),
        requested_by=current_user.id,
        status="pending"
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

@router.get("/poi/{poi_id}/ndvi", response_model=List[SatelliteDataResponse])
async def get_ndvi_by_poi(
    poi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer l'historique NDVI d'une parcelle"""
    data = db.query(SatelliteData).filter(
        SatelliteData.poi_id == poi_id,
        SatelliteData.ndvi.isnot(None)
    ).order_by(SatelliteData.acquisition_date.desc()).all()
    return data
