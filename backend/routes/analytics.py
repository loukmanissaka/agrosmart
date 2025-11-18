from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from models.database import get_db
from services.spatial_analytics import SpatialAnalytics

router = APIRouter()

@router.get("/clusters")
async def get_clusters(
    poi_type: str,
    region: Optional[str] = None,
    db: Session = Depends(get_db)
):
    analytics = SpatialAnalytics(db)
    clusters = analytics.find_clusters(poi_type, region)
    return {"clusters": clusters}

@router.get("/accessibility")
async def get_accessibility(
    poi_type: str,
    max_distance_km: float = 20,
    db: Session = Depends(get_db)
):
    analytics = SpatialAnalytics(db)
    result = analytics.accessibility_analysis(poi_type, max_distance_km)
    return result

@router.get("/hotspots")
async def get_hotspots(
    poi_type: str,
    grid_size_km: float = 10,
    db: Session = Depends(get_db)
):
    analytics = SpatialAnalytics(db)
    hotspots = analytics.hotspot_analysis(poi_type, grid_size_km)
    return {"hotspots": hotspots}

