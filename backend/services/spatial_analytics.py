import numpy as np
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.functions import ST_X, ST_Y

from models.poi import POI

class SpatialAnalytics:
    def __init__(self, db: Session):
        self.db = db
    
    def find_clusters(
        self,
        poi_type: str,
        region: Optional[str] = None,
        min_cluster_size: int = 3,
        max_distance_km: float = 10
    ) -> List[Dict]:
        try:
            from sklearn.cluster import DBSCAN
        except ImportError:
            return []
        
        query = self.db.query(
            POI.id,
            POI.name,
            ST_X(POI.location).label('longitude'),
            ST_Y(POI.location).label('latitude')
        ).filter(POI.type == poi_type)
        
        if region:
            query = query.filter(POI.region == region)
        
        pois = query.all()
        
        if len(pois) < min_cluster_size:
            return []
        
        coords = np.array([[p.latitude, p.longitude] for p in pois])
        eps = max_distance_km / 111
        
        clustering = DBSCAN(eps=eps, min_samples=min_cluster_size).fit(coords)
        labels = clustering.labels_
        
        clusters = {}
        for i, label in enumerate(labels):
            if label == -1:
                continue
            
            if label not in clusters:
                clusters[label] = []
            
            clusters[label].append({
                'id': pois[i].id,
                'name': pois[i].name,
                'latitude': pois[i].latitude,
                'longitude': pois[i].longitude
            })
        
        result = []
        for cluster_id, members in clusters.items():
            lats = [m['latitude'] for m in members]
            lons = [m['longitude'] for m in members]
            
            result.append({
                'cluster_id': int(cluster_id),
                'size': len(members),
                'center': {
                    'latitude': float(np.mean(lats)),
                    'longitude': float(np.mean(lons))
                },
                'members': members
            })
        
        return result
    
    def accessibility_analysis(
        self,
        poi_type: str,
        max_distance_km: float = 20
    ) -> Dict:
        service_pois = self.db.query(
            POI.id,
            ST_X(POI.location).label('longitude'),
            ST_Y(POI.location).label('latitude')
        ).filter(POI.type == poi_type).all()
        
        farms = self.db.query(
            POI.id,
            ST_X(POI.location).label('longitude'),
            ST_Y(POI.location).label('latitude')
        ).filter(POI.type == 'Exploitation Agricole').all()
        
        accessible = 0
        total_dist = 0
        
        for farm in farms:
            min_dist = min([
                self._haversine(farm.latitude, farm.longitude, s.latitude, s.longitude)
                for s in service_pois
            ]) if service_pois else float('inf')
            
            if min_dist <= max_distance_km:
                accessible += 1
                total_dist += min_dist
        
        coverage = (accessible / len(farms) * 100) if farms else 0
        avg_dist = (total_dist / accessible) if accessible > 0 else 0
        
        return {
            'service_type': poi_type,
            'total_farms': len(farms),
            'accessible_farms': accessible,
            'coverage_rate_percent': round(coverage, 2),
            'average_distance_km': round(avg_dist, 2),
            'service_points': len(service_pois)
        }
    
    def hotspot_analysis(self, poi_type: str, grid_size_km: float = 10) -> List[Dict]:
        pois = self.db.query(
            POI.id,
            ST_X(POI.location).label('longitude'),
            ST_Y(POI.location).label('latitude')
        ).filter(POI.type == poi_type).all()
        
        if len(pois) < 3:
            return []
        
        lons = [p.longitude for p in pois]
        lats = [p.latitude for p in pois]
        
        min_lon, max_lon = min(lons), max(lons)
        min_lat, max_lat = min(lats), max(lats)
        
        grid_deg = grid_size_km / 111
        
        grid_counts = {}
        for poi in pois:
            grid_x = int((poi.longitude - min_lon) / grid_deg)
            grid_y = int((poi.latitude - min_lat) / grid_deg)
            key = (grid_x, grid_y)
            grid_counts[key] = grid_counts.get(key, 0) + 1
        
        if not grid_counts:
            return []
        
        avg_count = np.mean(list(grid_counts.values()))
        std_count = np.std(list(grid_counts.values()))
        threshold = avg_count + std_count
        
        hotspots = []
        for (grid_x, grid_y), count in grid_counts.items():
            if count >= threshold:
                center_lon = min_lon + (grid_x + 0.5) * grid_deg
                center_lat = min_lat + (grid_y + 0.5) * grid_deg
                
                hotspots.append({
                    'center': {'latitude': center_lat, 'longitude': center_lon},
                    'count': count,
                    'intensity': count / avg_count if avg_count > 0 else 0
                })
        
        return sorted(hotspots, key=lambda x: x['count'], reverse=True)
    
    def _haversine(self, lat1, lon1, lat2, lon2):
        R = 6371
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        return R * c