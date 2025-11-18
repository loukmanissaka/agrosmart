import requests
import logging
from typing import List, Dict
from sqlalchemy.orm import Session
from geoalchemy2.elements import WKTElement

from models.poi import POI
from models.weather import WeatherData

logger = logging.getLogger(__name__)

class DataIngestionService:
    def __init__(self):
        self.overpass_url = "https://overpass-api.de/api/interpreter"
        self.weather_api = "https://api.open-meteo.com/v1/forecast"
    
    def ingest_osm_data(
        self,
        db: Session,
        bbox: tuple,
        region: str,
        country: str = "Senegal"
    ) -> int:
        tags = {
            'amenity': ['marketplace'],
            'landuse': ['farmland', 'farmyard'],
            'man_made': ['water_well', 'storage_tank']
        }
        
        query = self._build_overpass_query(bbox, tags)
        
        try:
            response = requests.post(
                self.overpass_url,
                data={'data': query},
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            
            inserted = 0
            for element in data.get('elements', []):
                poi_data = self._transform_osm_element(element, region, country)
                if poi_data:
                    existing = db.query(POI).filter(
                        POI.osm_id == poi_data['osm_id']
                    ).first()
                    
                    if not existing:
                        db_poi = POI(**poi_data)
                        db.add(db_poi)
                        inserted += 1
            
            db.commit()
            logger.info(f"Inserted {inserted} POIs for {region}")
            return inserted
            
        except Exception as e:
            logger.error(f"OSM ingestion error: {e}")
            db.rollback()
            return 0
    
    def _build_overpass_query(self, bbox: tuple, tags: Dict) -> str:
        min_lat, min_lon, max_lat, max_lon = bbox
        queries = []
        
        for key, values in tags.items():
            for value in values:
                queries.append(
                    f'node["{key}"="{value}"]({min_lat},{min_lon},{max_lat},{max_lon});'
                )
        
        return f"[out:json][timeout:60];({' '.join(queries)});out center;"
    
    def _transform_osm_element(self, element: Dict, region: str, country: str) -> Dict:
        tags = element.get('tags', {})
        
        if element['type'] == 'node':
            lat, lon = element['lat'], element['lon']
        elif 'center' in element:
            lat, lon = element['center']['lat'], element['center']['lon']
        else:
            return None
        
        name = tags.get('name', f"POI {element['id']}")
        poi_type = self._determine_poi_type(tags)
        
        return {
            'name': name,
            'type': poi_type,
            'description': tags.get('description', ''),
            'region': region,
            'country': country,
            'location': WKTElement(f'POINT({lon} {lat})', srid=4326),
            'osm_id': str(element['id']),
            'is_verified': True
        }
    
    def _determine_poi_type(self, tags: Dict) -> str:
        if tags.get('amenity') == 'marketplace':
            return 'Marché Local'
        elif tags.get('landuse') in ['farmland', 'farmyard']:
            return 'Exploitation Agricole'
        elif tags.get('man_made') == 'water_well':
            return 'Point d\'Eau'
        elif tags.get('man_made') == 'storage_tank':
            return 'Entrepôt'
        return 'Autre'