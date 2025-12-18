#!/usr/bin/env python3
"""
Script pour charger des données d'exemple dans AgroSmart Africa
Compatible avec la structure réelle de la base de données
"""

import sys
import os
sys.path.insert(0, '/app')

from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import random

# Configuration depuis les variables d'environnement
DB_USER = os.getenv('POSTGRES_USER', 'agrismart_user')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'agrismart_secure_2024')
DB_HOST = os.getenv('POSTGRES_HOST', 'postgres')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_NAME = os.getenv('POSTGRES_DB', 'agrismart_db')

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def create_sample_data():
    """Crée des données d'exemple pour AgroSmart"""
    
    print(f"🔗 Connexion à la base de données: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Vérifier si des données existent déjà
        result = session.execute(text("SELECT COUNT(*) FROM pois"))
        poi_count = result.scalar()
        
        if poi_count > 0:
            print(f"\n⚠️  La base contient déjà {poi_count} POIs.")
            response = input("Voulez-vous supprimer et recréer les données ? (y/N): ")
            if response.lower() != 'y':
                print("❌ Opération annulée.")
                return
            
            # Supprimer les données existantes (ordre important pour les FK)
            print("\n🗑️  Suppression des données existantes...")
            session.execute(text("DELETE FROM observations"))
            session.execute(text("DELETE FROM weather_data"))
            session.execute(text("DELETE FROM satellite_data"))
            session.execute(text("DELETE FROM satellite_requests"))
            session.execute(text("DELETE FROM crops"))
            session.execute(text("DELETE FROM routes"))
            session.execute(text("DELETE FROM pois"))
            session.commit()
            print("✅ Données supprimées")
        
        print("\n🌾 Début du chargement des données d'exemple...")
        
        # 1. Créer des POIs (Points d'intérêt - parcelles agricoles)
        print("\n📍 Création des POIs (parcelles)...")
        
        pois_data = [
            {
                'name': 'Parcelle Nord - Thiès',
                'type': 'field',
                'location': 'POINT(-16.9260 14.7889)'
            },
            {
                'name': 'Parcelle Sud - Kaolack',
                'type': 'field',
                'location': 'POINT(-16.0761 14.1339)'
            },
            {
                'name': 'Parcelle Est - Tambacounda',
                'type': 'field',
                'location': 'POINT(-13.6694 13.7708)'
            },
            {
                'name': 'Parcelle Côtière - Saint-Louis',
                'type': 'field',
                'location': 'POINT(-16.4589 16.0306)'
            },
            {
                'name': 'Ferme Pilote - Dakar',
                'type': 'farm',
                'location': 'POINT(-17.4677 14.7167)'
            },
            {
                'name': 'Zone Maraîchère - Rufisque',
                'type': 'field',
                'location': 'POINT(-17.2750 14.7167)'
            }
        ]
        
        poi_ids = []
        for poi in pois_data:
            result = session.execute(
                text("""
                    INSERT INTO pois (name, type, location, created_at)
                    VALUES (:name, :type, ST_GeomFromText(:location, 4326), NOW())
                    RETURNING id
                """),
                poi
            )
            poi_id = result.fetchone()[0]
            poi_ids.append(poi_id)
            print(f"  ✓ Créé: {poi['name']} (ID: {poi_id})")
        
        session.commit()
        
        # 2. Créer des cultures pour chaque parcelle
        print("\n🌱 Création des cultures...")
        
        crops_config = [
            {'type': 'millet', 'varieties': ['Souna 3', 'IBV 8004'], 'season_days': 120},
            {'type': 'maïs', 'varieties': ['Swan', 'Obatanpa'], 'season_days': 110},
            {'type': 'arachide', 'varieties': ['73-33', 'Fleur 11'], 'season_days': 90},
            {'type': 'riz', 'varieties': ['Sahel 108', 'Nerica'], 'season_days': 130},
            {'type': 'tomate', 'varieties': ['Roma', 'Mongal F1'], 'season_days': 80},
        ]
        
        crop_ids = []
        for i, poi_id in enumerate(poi_ids[:5]):
            crop_config = crops_config[i % len(crops_config)]
            variety = random.choice(crop_config['varieties'])
            
            planting_date = datetime.now() - timedelta(days=random.randint(20, 60))
            expected_harvest = planting_date + timedelta(days=crop_config['season_days'])
            
            crop_data = {
                'poi_id': poi_id,
                'crop_type': crop_config['type'],
                'variety': variety,
                'planting_date': planting_date,
                'expected_harvest_date': expected_harvest,
                'surface_hectares': round(random.uniform(2.5, 15.0), 2),
                'expected_yield_tonnes': round(random.uniform(5.0, 25.0), 2),
                'irrigation_type': random.choice(['pluvial', 'goutte-à-goutte', 'aspersion']),
                'status': random.choice(['planted', 'growing', 'flowering']),
                'seed_cost': round(random.uniform(50000, 150000), 2),
                'fertilizer_cost': round(random.uniform(100000, 300000), 2),
                'labor_cost': round(random.uniform(200000, 500000), 2),
                'season': '2024-2025',
                'created_by': 1
            }
            
            result = session.execute(
                text("""
                    INSERT INTO crops (
                        poi_id, crop_type, variety, planting_date, expected_harvest_date,
                        surface_hectares, expected_yield_tonnes, irrigation_type, status,
                        seed_cost, fertilizer_cost, labor_cost, season, created_by,
                        created_at, updated_at
                    ) VALUES (
                        :poi_id, :crop_type, :variety, :planting_date, :expected_harvest_date,
                        :surface_hectares, :expected_yield_tonnes, :irrigation_type, :status,
                        :seed_cost, :fertilizer_cost, :labor_cost, :season, :created_by,
                        NOW(), NOW()
                    )
                    RETURNING id
                """),
                crop_data
            )
            crop_id = result.fetchone()[0]
            crop_ids.append(crop_id)
            print(f"  ✓ Culture créée: {crop_config['type']} ({variety}) sur parcelle {poi_id} (Crop ID: {crop_id})")
        
        session.commit()
        
        # 3. Créer des données météo historiques
        print("\n🌤️  Création des données météorologiques...")
        
        weather_count = 0
        for poi_id in poi_ids[:5]:
            for days_ago in range(30, 0, -1):
                forecast_date = datetime.now() - timedelta(days=days_ago)
                
                base_temp = 28 + 5 * random.random()
                temp_variation = 8 * (days_ago % 7) / 7
                
                weather_data = {
                    'poi_id': poi_id,
                    'temperature_celsius': round(base_temp + temp_variation, 1),
                    'humidity_percent': round(random.uniform(45, 85), 1),
                    'rainfall_mm': round(random.uniform(0, 35), 1) if random.random() > 0.65 else 0,
                    'wind_speed_kmh': round(random.uniform(8, 35), 1),
                    'forecast_date': forecast_date.date(),
                    'recorded_at': forecast_date
                }
                
                session.execute(
                    text("""
                        INSERT INTO weather_data (
                            poi_id, temperature_celsius, humidity_percent, rainfall_mm,
                            wind_speed_kmh, forecast_date, recorded_at
                        ) VALUES (
                            :poi_id, :temperature_celsius, :humidity_percent, :rainfall_mm,
                            :wind_speed_kmh, :forecast_date, :recorded_at
                        )
                    """),
                    weather_data
                )
                weather_count += 1
            
            print(f"  ✓ 30 jours de données météo pour POI {poi_id}")
        
        session.commit()
        print(f"  📊 Total: {weather_count} entrées météo créées")
        
        # 4. Créer des observations de terrain (STRUCTURE CORRECTE)
        print("\n👁️  Création des observations de terrain...")
        
        observation_templates = {
            'disease': [
                {'title': 'Maladie foliaire', 'description': 'Taches foliaires détectées sur quelques plants', 'severity': 'medium'},
                {'title': 'Mildiou', 'description': 'Présence de mildiou sur feuilles inférieures', 'severity': 'high'},
                {'title': 'Rouille', 'description': 'Rouille observée, traitement recommandé', 'severity': 'medium'},
                {'title': 'Flétrissement', 'description': 'Flétrissement bactérien suspecté', 'severity': 'high'},
            ],
            'pest': [
                {'title': 'Chenilles', 'description': 'Chenilles observées sur les feuilles', 'severity': 'medium'},
                {'title': 'Pucerons', 'description': 'Présence de pucerons en faible densité', 'severity': 'low'},
                {'title': 'Criquets', 'description': 'Attaque de criquets en bordure de parcelle', 'severity': 'high'},
                {'title': 'Nématodes', 'description': 'Nématodes détectés au niveau racinaire', 'severity': 'medium'},
            ],
            'growth': [
                {'title': 'Croissance normale', 'description': 'Croissance normale, plants vigoureux', 'severity': 'low'},
                {'title': 'Bon développement', 'description': 'Développement racinaire satisfaisant', 'severity': 'low'},
                {'title': 'Floraison', 'description': 'Floraison débutée, bon état général', 'severity': 'low'},
                {'title': 'Tallage optimal', 'description': 'Tallage optimal observé', 'severity': 'low'},
            ],
            'irrigation': [
                {'title': 'Stress hydrique', 'description': 'Stress hydrique léger observé', 'severity': 'medium'},
                {'title': 'Irrigation OK', 'description': 'Irrigation effectuée, bon débit', 'severity': 'low'},
                {'title': 'Sol humide', 'description': 'Sol humide, pas d\'irrigation nécessaire', 'severity': 'low'},
                {'title': 'Système fonctionnel', 'description': 'Système goutte-à-goutte fonctionnel', 'severity': 'low'},
            ],
            'harvest': [
                {'title': 'Récolte partielle', 'description': 'Récolte partielle effectuée (20%)', 'severity': 'low'},
                {'title': 'Récolte prévue', 'description': 'Début de la récolte prévu dans 2 semaines', 'severity': 'low'},
                {'title': 'Maturité atteinte', 'description': 'Maturité optimale atteinte', 'severity': 'low'},
                {'title': 'Bon rendement', 'description': 'Rendement supérieur aux prévisions', 'severity': 'low'},
            ]
        }
        
        obs_count = 0
        
        for i, (poi_id, crop_id) in enumerate(zip(poi_ids[:5], crop_ids)):
            num_observations = random.randint(4, 10)
            for _ in range(num_observations):
                obs_date = datetime.now() - timedelta(days=random.randint(1, 45))
                obs_type = random.choice(list(observation_templates.keys()))
                obs_template = random.choice(observation_templates[obs_type])
                
                # Données météo aléatoires pour l'observation
                temp = round(random.uniform(25, 35), 1)
                humidity = round(random.uniform(40, 90), 1)
                
                obs_data = {
                    'crop_id': crop_id,
                    'poi_id': poi_id,
                    'observation_type': obs_type,
                    'title': obs_template['title'],
                    'description': obs_template['description'],
                    'severity': obs_template['severity'],
                    'temperature_celsius': temp,
                    'humidity_percent': humidity,
                    'weather_condition': random.choice(['ensoleillé', 'nuageux', 'pluvieux']),
                    'status': random.choice(['pending', 'in_progress', 'resolved']),
                    'observer_id': 1,  # ID de l'utilisateur observateur
                    'created_at': obs_date
                }
                
                # Ajouter des recommandations pour les observations sévères
                if obs_template['severity'] in ['high', 'medium']:
                    recommendations = {
                        'disease': 'Appliquer un traitement fongicide approprié',
                        'pest': 'Utiliser un insecticide biologique ou chimique selon le niveau d\'infestation',
                        'irrigation': 'Ajuster le calendrier d\'irrigation'
                    }
                    obs_data['recommendations'] = recommendations.get(obs_type, 'Surveiller l\'évolution')
                
                session.execute(
                    text("""
                        INSERT INTO observations (
                            crop_id, poi_id, observation_type, title, description,
                            severity, recommendations, temperature_celsius, humidity_percent,
                            weather_condition, status, observer_id, created_at
                        ) VALUES (
                            :crop_id, :poi_id, :observation_type, :title, :description,
                            :severity, :recommendations, :temperature_celsius, :humidity_percent,
                            :weather_condition, :status, :observer_id, :created_at
                        )
                    """),
                    obs_data
                )
                obs_count += 1
            
            print(f"  ✓ {num_observations} observations créées pour POI {poi_id} / Crop {crop_id}")
        
        session.commit()
        print(f"  📊 Total: {obs_count} observations créées")
        
        # 5. Créer des routes de visite
        print("\n🛣️  Création des routes...")
        
        routes_data = [
            {
                'name': 'Circuit Thiès-Kaolack',
                'geometry': 'LINESTRING(-16.9260 14.7889, -16.5000 14.4500, -16.0761 14.1339)'
            },
            {
                'name': 'Route côtière Saint-Louis',
                'geometry': 'LINESTRING(-16.4589 16.0306, -16.5000 15.5000, -17.4677 14.7167)'
            },
            {
                'name': 'Tournée Est',
                'geometry': 'LINESTRING(-17.4677 14.7167, -15.0000 14.0000, -13.6694 13.7708)'
            }
        ]
        
        for route in routes_data:
            session.execute(
                text("""
                    INSERT INTO routes (name, geometry, created_at)
                    VALUES (:name, ST_GeomFromText(:geometry, 4326), NOW())
                """),
                route
            )
            print(f"  ✓ Route créée: {route['name']}")
        
        session.commit()
        
        # Afficher les statistiques finales
        print("\n" + "="*70)
        print("✅ CHARGEMENT TERMINÉ AVEC SUCCÈS!")
        print("="*70)
        
        stats = {
            'pois': session.execute(text("SELECT COUNT(*) FROM pois")).scalar(),
            'crops': session.execute(text("SELECT COUNT(*) FROM crops")).scalar(),
            'weather': session.execute(text("SELECT COUNT(*) FROM weather_data")).scalar(),
            'observations': session.execute(text("SELECT COUNT(*) FROM observations")).scalar(),
            'routes': session.execute(text("SELECT COUNT(*) FROM routes")).scalar(),
            'users': session.execute(text("SELECT COUNT(*) FROM users")).scalar(),
        }
        
        print(f"\n📊 Statistiques de la base de données:")
        print(f"  • Utilisateurs: {stats['users']}")
        print(f"  • POIs (parcelles): {stats['pois']}")
        print(f"  • Cultures: {stats['crops']}")
        print(f"  • Données météo: {stats['weather']}")
        print(f"  • Observations: {stats['observations']}")
        print(f"  • Routes: {stats['routes']}")
        
        print("\n✨ Votre base de données est maintenant prête à l'emploi!")
        print("\n🔗 Vous pouvez maintenant:")
        print("  • Accéder au dashboard: http://localhost/dashboard")
        print("  • Consulter l'API: http://localhost:8000/docs")
        print("  • Utiliser Airflow: http://localhost:8080")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Erreur lors du chargement des données: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        session.close()
        engine.dispose()

if __name__ == "__main__":
    create_sample_data()