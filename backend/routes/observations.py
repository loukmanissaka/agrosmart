
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from models.database import get_db
from models.observation import Observation
from utils.security import get_current_active_user
from models.user import User

router = APIRouter(prefix="/api/observations")

# Schémas Pydantic
class ObservationBase(BaseModel):
    crop_id: Optional[int] = None
    poi_id: int
    observation_type: str
    title: str
    description: Optional[str] = None
    severity: Optional[str] = "faible"
    status: str = "ouverte"

class ObservationResponse(ObservationBase):
    id: int
    observer_id: int
    observation_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[ObservationResponse])
async def get_observations(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    observation_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer toutes les observations"""
    query = db.query(Observation)
    if status:
        query = query.filter(Observation.status == status)
    if observation_type:
        query = query.filter(Observation.observation_type == observation_type)
    observations = query.offset(skip).limit(limit).all()
    return observations

@router.get("/{observation_id}", response_model=ObservationResponse)
async def get_observation(
    observation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer une observation par ID"""
    observation = db.query(Observation).filter(Observation.id == observation_id).first()
    if not observation:
        raise HTTPException(status_code=404, detail="Observation non trouvée")
    return observation

@router.post("/", response_model=ObservationResponse, status_code=status.HTTP_201_CREATED)
async def create_observation(
    observation: ObservationBase,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Créer une nouvelle observation"""
    db_observation = Observation(
        **observation.dict(),
        observer_id=current_user.id,
        observation_date=datetime.utcnow()
    )
    db.add(db_observation)
    db.commit()
    db.refresh(db_observation)
    return db_observation

@router.get("/poi/{poi_id}", response_model=List[ObservationResponse])
async def get_observations_by_poi(
    poi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer toutes les observations d'une parcelle"""
    observations = db.query(Observation).filter(Observation.poi_id == poi_id).all()
    return observations
