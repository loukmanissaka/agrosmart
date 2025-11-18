"""
Script pour initialiser la base de données AgriSmart Africa
Amélioré pour fonctionner automatiquement dans Docker
"""

import sys
import time
import os
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from models.database import engine, Base, SessionLocal
from models.user import User
from models.poi import POI
from models.route import Route
from models.weather import WeatherData
from models.crop import Crop
from models.observation import Observation
from models.satellite_data import SatelliteData, SatelliteRequest

# Configuration
MAX_RETRIES = 30
RETRY_DELAY = 2
AUTO_CREATE_SAMPLE_DATA = os.getenv('CREATE_SAMPLE_DATA', 'true').lower() == 'true'


def wait_for_db(max_retries=MAX_RETRIES):
    """Attendre que PostgreSQL soit prêt"""
    print(f"🔄 Connexion à la base de données...")
    
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"✅ Base de données accessible (tentative {attempt}/{max_retries})")
            return True
        except OperationalError as e:
            if attempt < max_retries:
                print(f"⏳ En attente... ({attempt}/{max_retries})")
                time.sleep(RETRY_DELAY)
            else:
                print(f"❌ Impossible de se connecter après {max_retries} tentatives")
                print(f"Erreur: {e}")
                return False
    return False


def verify_postgis():
    """Vérifier que PostGIS est bien activé"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT PostGIS_Version();"))
            version = result.scalar()
            print(f"✅ PostGIS version: {version}")
            return True
    except Exception as e:
        print(f"⚠️  PostGIS non disponible: {e}")
        return False


def init_database():
    """
    Créer toutes les tables dans la base de données
    """
    print("🚀 Initialisation de la base de données AgriSmart Africa...")
    
    try:
        # Créer toutes les tables
        print("📊 Création des tables...")
        Base.metadata.create_all(bind=engine)
        
        print("✅ Tables créées avec succès!")
        print("\n📋 Tables disponibles:")
        print("   - users (Utilisateurs)")
        print("   - pois (Points d'intérêt / Parcelles)")
        print("   - routes (Itinéraires)")
        print("   - weather_data (Données météo)")
        print("   - crops (Cultures)")
        print("   - observations (Observations terrain)")
        print("   - satellite_data (Données satellites)")
        print("   - satellite_requests (Requêtes satellites)")
        
        print("\n🎉 Base de données initialisée avec succès!")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        import traceback
        traceback.print_exc()
        return False


def create_sample_data():
    """
    Créer des données d'exemple (optionnel)
    """
    import bcrypt
    from datetime import date, datetime, timedelta
    from geoalchemy2.elements import WKTElement
    
    print("\n📦 Création de données d'exemple...")
    
    db = SessionLocal()
    
    try:
        # 1. Créer un utilisateur admin si n'existe pas
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            # Utiliser bcrypt directement pour éviter les problèmes avec passlib
            password = "admin123"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')
            
            admin = User(
                username="admin",
                email="admin@agrismart.sn",
                hashed_password=hashed,
                full_name="Admin AgriSmart",
                organization="AgriSmart Africa",
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print("   ✅ Utilisateur admin créé (username: admin, password: admin123)")
        else:
            print("   ℹ️  Utilisateur admin existe déjà")
        
        # 2. Créer quelques parcelles exemple
        if db.query(POI).count() == 0:
            parcelles = [
                POI(
                    name="Exploitation Thiès",
                    type="exploitation",
                    description="Grande exploitation maraîchère",
                    region="Thiès",
                    country="Senegal",
                    location=WKTElement('POINT(-16.9335 14.7890)', srid=4326),
                    surface_hectares=25.5,
                    production_tonnes=150.0,
                    created_by=admin.id
                ),
                POI(
                    name="Ferme Kaolack",
                    type="exploitation",
                    description="Culture céréalière",
                    region="Kaolack",
                    country="Senegal",
                    location=WKTElement('POINT(-16.0736 14.1520)', srid=4326),
                    surface_hectares=45.0,
                    production_tonnes=280.0,
                    created_by=admin.id
                )
            ]
            db.add_all(parcelles)
            db.commit()
            print(f"   ✅ {len(parcelles)} parcelles créées")
            
            # 3. Créer des cultures pour ces parcelles
            today = date.today()
            crops = [
                Crop(
                    poi_id=parcelles[0].id,
                    crop_type="Tomate",
                    variety="Roma",
                    planting_date=today - timedelta(days=60),
                    expected_harvest_date=today + timedelta(days=30),
                    surface_hectares=10.0,
                    expected_yield_tonnes=45.0,
                    irrigation_type="goutte-à-goutte",
                    status="en_cours",
                    season="2024-2025",
                    created_by=admin.id
                ),
                Crop(
                    poi_id=parcelles[1].id,
                    crop_type="Maïs",
                    variety="Hybride",
                    planting_date=today - timedelta(days=90),
                    expected_harvest_date=today + timedelta(days=60),
                    surface_hectares=30.0,
                    expected_yield_tonnes=120.0,
                    irrigation_type="pluvial",
                    status="en_cours",
                    season="2024-2025",
                    created_by=admin.id
                )
            ]
            db.add_all(crops)
            db.commit()
            print(f"   ✅ {len(crops)} cultures créées")
            
            # 4. Créer une observation
            observation = Observation(
                crop_id=crops[0].id,
                poi_id=parcelles[0].id,
                observation_type="croissance",
                title="Bonne croissance observée",
                description="Les plants montrent une croissance vigoureuse",
                severity="faible",
                status="fermée",
                observer_id=admin.id
            )
            db.add(observation)
            db.commit()
            print("   ✅ Observation créée")
        else:
            print("   ℹ️  Des données existent déjà, création ignorée")
        
        print("\n✨ Données d'exemple créées avec succès!")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des données: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("  AGRISMART AFRICA - Initialisation Base de Données")
    print("=" * 60)
    
    # 1. Attendre que la DB soit prête
    if not wait_for_db():
        sys.exit(1)
    
    # 2. Vérifier PostGIS
    verify_postgis()
    
    # 3. Initialiser la base
    if not init_database():
        sys.exit(1)
    
    # 4. Créer des données d'exemple (automatique en Docker, interactif en local)
    if AUTO_CREATE_SAMPLE_DATA:
        create_sample_data()
    else:
        response = input("\n❓ Voulez-vous créer des données d'exemple? (o/n): ")
        if response.lower() in ['o', 'oui', 'y', 'yes']:
            create_sample_data()
    
    print("\n" + "=" * 60)
    print("✅ Initialisation terminée!")
    print("=" * 60)
    print("\n📝 Prochaines étapes:")
    print("   1. Testez l'API: http://localhost:8000/docs")
    print("   2. Connectez-vous avec: admin / admin123")
    print("   3. Explorez le dashboard: http://localhost")
    print("   4. Airflow: http://localhost:8080 (admin / admin123)")
    print("\n")