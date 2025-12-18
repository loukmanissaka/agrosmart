import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import SessionLocal
from models.poi import POI
from geoalchemy2.elements import WKTElement
import random

def seed_pois():
    db = SessionLocal()
    
    regions = [
        {'name': 'Dakar', 'lat': 14.7167, 'lon': -17.4677},
        {'name': 'Thiès', 'lat': 14.7886, 'lon': -16.9325},
        {'name': 'Kaolack', 'lat': 14.1542, 'lon': -16.0767},
        {'name': 'Saint-Louis', 'lat': 16.0179, 'lon': -16.4897},
        {'name': 'Ziguinchor', 'lat': 12.5681, 'lon': -16.2733},
    ]
    
    poi_types = [
        'Exploitation Agricole',
        'Coopérative',
        'Marché Local',
        'Point d\'Eau',
        'Entrepôt'
    ]
    
    try:
        count = 0
        for region in regions:
            for poi_type in poi_types:
                for i in range(random.randint(5, 10)):
                    lat = region['lat'] + random.uniform(-0.2, 0.2)
                    lon = region['lon'] + random.uniform(-0.2, 0.2)
                    
                    poi = POI(
                        name=f"{poi_type} {region['name']} {i+1}",
                        type=poi_type,
                        description=f"Description de {poi_type}",
                        region=region['name'],
                        country='Senegal',
                        location=WKTElement(f'POINT({lon} {lat})', srid=4326),
                        surface_hectares=random.uniform(5, 50) if poi_type == 'Exploitation Agricole' else None,
                        production_tonnes=random.uniform(50, 500) if poi_type == 'Exploitation Agricole' else None,
                        members_count=random.randint(20, 200) if poi_type == 'Coopérative' else None,
                        is_verified=random.choice([True, False])
                    )
                    db.add(poi)
                    count += 1
        
        db.commit()
        print(f"✓ {count} POIs créés avec succès!")
        
    except Exception as e:
        print(f"Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_pois()
