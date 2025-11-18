import requests
import numpy as np
from typing import List, Tuple, Optional, Dict
from sqlalchemy.orm import Session
from geoalchemy2.functions import ST_X, ST_Y

from models.poi import POI

class RoutingService:
    def __init__(self):
        self.osrm_url = "http://router.project-osrm.org/route/v1/driving"
    
    def calculate_route(
        self,
        waypoints: List[Tuple[float, float]],
        vehicle: str = "car"
    ) -> Optional[Dict]:
        if len(waypoints) < 2:
            return None
        
        coords = ";".join([f"{lon},{lat}" for lat, lon in waypoints])
        url = f"{self.osrm_url}/{coords}"
        
        params = {
            'overview': 'full',
            'geometries': 'geojson'
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['code'] != 'Ok':
                return None
            
            route = data['routes'][0]
            
            return {
                'total_distance_km': route['distance'] / 1000,
                'total_duration_minutes': route['duration'] / 60,
                'geometry': route['geometry']['coordinates']
            }
        except Exception as e:
            print(f"Routing error: {e}")
            return None
    
    def optimize_multi_stop(
        self,
        db: Session,
        depot_id: int,
        stop_ids: List[int],
        return_to_depot: bool = True
    ) -> Optional[Dict]:
        # Get POIs
        all_ids = [depot_id] + stop_ids
        pois = db.query(
            POI.id,
            ST_Y(POI.location).label('latitude'),
            ST_X(POI.location).label('longitude')
        ).filter(POI.id.in_(all_ids)).all()
        
        if len(pois) < len(all_ids):
            return None
        
        # Simple nearest neighbor TSP
        poi_dict = {p.id: (p.latitude, p.longitude) for p in pois}
        depot_coords = poi_dict[depot_id]
        
        # Calculate tour
        unvisited = set(stop_ids)
        tour = [depot_id]
        current = depot_id
        
        while unvisited:
            nearest = min(unvisited, key=lambda x: self._distance(
                poi_dict[current], poi_dict[x]
            ))
            tour.append(nearest)
            unvisited.remove(nearest)
            current = nearest
        
        if return_to_depot:
            tour.append(depot_id)
        
        # Calculate route
        waypoints = [poi_dict[poi_id] for poi_id in tour]
        route = self.calculate_route(waypoints)
        
        if route:
            route['waypoint_order'] = tour
        
        return route
    
    def _distance(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        lat1, lon1 = p1
        lat2, lon2 = p2
        R = 6371
        
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        return R * c
