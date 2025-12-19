"""
Endpoint temporaire pour initialiser la base de données
À supprimer après utilisation !
"""
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from models.database import engine, Base, SessionLocal
from models.user import User
from models.poi import POI
from models.crop import Crop
from models.observation import Observation
from models.satellite_data import SatelliteData, SatelliteRequest
from models.weather import WeatherData
from models.route import Route
import bcrypt

router = APIRouter()

@router.post("/setup/init")
async def initialize_database():
    """
    Initialiser la base de données (À UTILISER UNE SEULE FOIS)
    """
    try:
        # 1. Activer PostGIS
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis_topology"))
            conn.commit()
        
        # 2. Créer les tables
        Base.metadata.create_all(bind=engine)
        
        # 3. Créer l'admin
        db = SessionLocal()
        existing = db.query(User).filter(User.username == 'admin').first()
        
        if existing:
            db.close()
            return {
                "status": "warning",
                "message": "Database already initialized",
                "admin": "already exists"
            }
        
        password = "admin123"
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        admin = User(
            username='admin',
            email='admin@agrismart.sn',
            hashed_password=hashed,
            full_name='Admin AgriSmart',
            organization='AgriSmart Africa',
            role='admin',
            is_active=True
        )
        
        db.add(admin)
        db.commit()
        db.close()
        
        return {
            "status": "success",
            "message": "Database initialized successfully",
            "admin_username": "admin",
            "admin_password": "admin123",
            "warning": "DELETE THIS ENDPOINT AFTER USE!"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
