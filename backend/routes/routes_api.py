from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from pydantic import BaseModel

from models.database import get_db
from services.routing import RoutingService

router = APIRouter()

class Waypoint(BaseModel):
    latitude: float
    longitude: float
    name: str = None

class RouteRequest(BaseModel):
    waypoints: List[Waypoint]
    vehicle: str = "car"

class RouteResponse(BaseModel):
    total_distance_km: float
    total_duration_minutes: float
    geometry: List[List[float]]

@router.post("/calculate", response_model=RouteResponse)
async def calculate_route(request: RouteRequest, db: Session = Depends(get_db)):
    routing_service = RoutingService()
    route = routing_service.calculate_route(
        [(w.latitude, w.longitude) for w in request.waypoints],
        request.vehicle
    )
    
    if not route:
        raise HTTPException(status_code=400, detail="Unable to calculate route")
    
    return route

class OptimizeRequest(BaseModel):
    depot_poi_id: int
    stop_poi_ids: List[int]
    return_to_depot: bool = True

@router.post("/optimize")
async def optimize_route(request: OptimizeRequest, db: Session = Depends(get_db)):
    routing_service = RoutingService()
    route = routing_service.optimize_multi_stop(
        db,
        request.depot_poi_id,
        request.stop_poi_ids,
        request.return_to_depot
    )
    
    if not route:
        raise HTTPException(status_code=400, detail="Unable to optimize route")
    
    return route
