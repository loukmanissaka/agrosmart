
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from pydantic import BaseModel
from models.database import get_db
from models.crop import Crop
from utils.security import get_current_active_user
from models.user import User

router = APIRouter(prefix="/api/crops")

# Schémas Pydantic
class CropBase(BaseModel):
    poi_id: int
    crop_type: str
    variety: Optional[str] = None
    planting_date: date
    expected_harvest_date: Optional[date] = None
    surface_hectares: Optional[float] = None
    expected_yield_tonnes: Optional[float] = None
    irrigation_type: Optional[str] = None
    status: str = "en_cours"
    season: Optional[str] = None
    notes: Optional[str] = None

class CropResponse(CropBase):
    id: int
    created_by: int
    created_at: date
    updated_at: date
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[CropResponse])
async def get_crops(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer toutes les cultures"""
    query = db.query(Crop)
    if status:
        query = query.filter(Crop.status == status)
    crops = query.offset(skip).limit(limit).all()
    return crops

@router.get("/{crop_id}", response_model=CropResponse)
async def get_crop(
    crop_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer une culture par ID"""
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Culture non trouvée")
    return crop

@router.post("/", response_model=CropResponse, status_code=status.HTTP_201_CREATED)
async def create_crop(
    crop: CropBase,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Créer une nouvelle culture"""
    db_crop = Crop(**crop.dict(), created_by=current_user.id)
    db.add(db_crop)
    db.commit()
    db.refresh(db_crop)
    return db_crop

@router.get("/poi/{poi_id}", response_model=List[CropResponse])
async def get_crops_by_poi(
    poi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer toutes les cultures d'une parcelle"""
    crops = db.query(Crop).filter(Crop.poi_id == poi_id).all()
    return crops
