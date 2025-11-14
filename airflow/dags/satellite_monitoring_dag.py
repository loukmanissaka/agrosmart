"""
DAG Airflow pour le monitoring par satellite et calcul NDVI
Fréquence : Tous les jours à 2h du matin
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
import logging
import requests
import json

logger = logging.getLogger(__name__)

API_BASE_URL = 'http://agrismart_api:8000'

def get_active_parcels(**context):
    """
    Récupérer la liste des parcelles actives à surveiller
    """
    logger.info("📍 Récupération des parcelles actives...")
    
    try:
        # Appel à l'API pour récupérer les parcelles avec cultures actives
        response = requests.get(
            f"{API_BASE_URL}/api/pois",
            params={'limit': 1000},
            timeout=30
        )
        
        if response.status_code == 200:
            pois = response.json()
            
            # Filtrer les parcelles agricoles
            agricultural_pois = [
                poi for poi in pois 
                if poi['type'] in ['exploitation', 'ferme', 'parcelle']
            ]
            
            logger.info(f"✅ {len(agricultural_pois)} parcelles agricoles trouvées")
            
            # Stocker dans XCom
            context['task_instance'].xcom_push(
                key='active_parcels',
                value=agricultural_pois
            )
            
            return len(agricultural_pois)
        else:
            logger.error(f"❌ Erreur API: {response.status_code}")
            return 0
            
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return 0

def check_satellite_availability(**context):
    """
    Vérifier la disponibilité de nouvelles images satellites
    """
    logger.info("🛰️  Vérification des images satellites disponibles...")
    
    parcels = context['task_instance'].xcom_pull(
        key='active_parcels',
        task_ids='get_active_parcels'
    )
    
    if not parcels:
        logger.warning("⚠️  Aucune parcelle à traiter")
        return 0
    
    # Simuler la vérification de disponibilité
    # En production, cela appellerait l'API Sentinel Hub ou similaire
    available_images = []
    
    for parcel in parcels[:10]:  # Limiter à 10 pour l'exemple
        # Simuler une recherche d'images
        image_info = {
            'poi_id': parcel['id'],
            'poi_name': parcel['name'],
            'latitude': parcel['latitude'],
            'longitude': parcel['longitude'],
            'images_found': 3,  # Simulé
            'latest_date': '2025-11-12',
            'cloud_coverage': 15.5
        }
        available_images.append(image_info)
        
        logger.info(f"📸 {parcel['name']}: {image_info['images_found']} images disponibles")
    
    context['task_instance'].xcom_push(
        key='available_images',
        value=available_images
    )
    
    logger.info(f"✅ {len(available_images)} parcelles avec images disponibles")
    return len(available_images)

def download_and_process_images(**context):
    """
    Télécharger et traiter les images satellites
    """
    logger.info("⬇️  Téléchargement et traitement des images...")
    
    available_images = context['task_instance'].xcom_pull(
        key='available_images',
        task_ids='check_satellite_availability'
    )
    
    if not available_images:
        logger.warning("⚠️  Aucune image à traiter")
        return 0
    
    processed_data = []
    
    for image_info in available_images:
        try:
            # Simuler le traitement d'image et calcul NDVI
            # En production: télécharger l'image, extraire les bandes, calculer NDVI
            
            # Simuler des valeurs NDVI
            import random
            ndvi_mean = round(random.uniform(0.5, 0.85), 2)
            
            ndvi_data = {
                'poi_id': image_info['poi_id'],
                'poi_name': image_info['poi_name'],
                'acquisition_date': image_info['latest_date'],
                'ndvi_mean': ndvi_mean,
                'ndvi_min': max(0, ndvi_mean - 0.15),
                'ndvi_max': min(1, ndvi_mean + 0.15),
                'ndvi_std': round(random.uniform(0.05, 0.15), 2),
                'cloud_coverage_percent': image_info['cloud_coverage'],
                'vegetation_health': classify_vegetation_health(ndvi_mean),
                'satellite_source': 'Sentinel-2'
            }
            
            processed_data.append(ndvi_data)
            
            logger.info(f"✅ {image_info['poi_name']}: NDVI = {ndvi_mean} "
                       f"({ndvi_data['vegetation_health']})")
            
        except Exception as e:
            logger.error(f"❌ Erreur traitement {image_info['poi_name']}: {e}")
    
    context['task_instance'].xcom_push(
        key='processed_ndvi',
        value=processed_data
    )
    
    logger.info(f"✅ {len(processed_data)} images traitées")
    return len(processed_data)

def classify_vegetation_health(ndvi_mean):
    """
    Classifier la santé de la végétation selon le NDVI
    """
    if ndvi_mean >= 0.8:
        return "excellent"
    elif ndvi_mean >= 0.7:
        return "bon"
    elif ndvi_mean >= 0.5:
        return "moyen"
    elif ndvi_mean >= 0.3:
        return "faible"
    else:
        return "critique"

def save_ndvi_to_database(**context):
    """
    Sauvegarder les données NDVI dans la base de données
    """
    logger.info("💾 Sauvegarde des données NDVI...")
    
    processed_data = context['task_instance'].xcom_pull(
        key='processed_ndvi',
        task_ids='download_and_process_images'
    )
    
    if not processed_data:
        logger.warning("⚠️  Aucune donnée NDVI à sauvegarder")
        return 0
    
    success_count = 0
    
    for ndvi_data in processed_data:
        try:
            # En production: appeler l'API pour sauvegarder
            # response = requests.post(
            #     f"{API_BASE_URL}/api/satellite/ndvi",
            #     json=ndvi_data
            # )
            
            logger.info(f"💾 Sauvegarde: {ndvi_data['poi_name']} - "
                       f"NDVI {ndvi_data['ndvi_mean']}")
            success_count += 1
            
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde: {e}")
    
    logger.info(f"✅ {success_count} enregistrements sauvegardés")
    return success_count

def generate_vegetation_alerts(**context):
    """
    Générer des alertes basées sur l'analyse NDVI
    """
    logger.info("🔔 Génération des alertes végétation...")
    
    processed_data = context['task_instance'].xcom_pull(
        key='processed_ndvi',
        task_ids='download_and_process_images'
    )
    
    if not processed_data:
        return 0
    
    alerts = []
    
    for data in processed_data:
        # Alerte NDVI faible
        if data['ndvi_mean'] < 0.4:
            alerts.append({
                'poi_id': data['poi_id'],
                'poi_name': data['poi_name'],
                'type': 'ndvi_faible',
                'severity': 'critique' if data['ndvi_mean'] < 0.3 else 'warning',
                'message': f"NDVI très faible détecté: {data['ndvi_mean']} - "
                          f"Santé: {data['vegetation_health']}",
                'ndvi_value': data['ndvi_mean'],
                'date': data['acquisition_date']
            })
        
        # Alerte déclin végétation (nécessiterait historique)
        # if ndvi_declining(data['poi_id']):
        #     alerts.append(...)
    
    if alerts:
        logger.warning(f"🚨 {len(alerts)} alertes générées!")
        for alert in alerts:
            logger.warning(f"⚠️  {alert['poi_name']}: {alert['message']}")
        
        # TODO: Envoyer les alertes
        # send_vegetation_alerts(alerts)
    else:
        logger.info("✅ Aucune alerte - Toutes les parcelles en bonne santé")
    
    context['task_instance'].xcom_push(key='alerts', value=alerts)
    return len(alerts)

def generate_ndvi_report(**context):
    """
    Générer un rapport récapitulatif
    """
    logger.info("📊 Génération du rapport NDVI...")
    
    processed_data = context['task_instance'].xcom_pull(
        key='processed_ndvi',
        task_ids='download_and_process_images'
    )
    
    alerts = context['task_instance'].xcom_pull(
        key='alerts',
        task_ids='generate_vegetation_alerts'
    )
    
    if not processed_data:
        return
    
    # Calculer les statistiques globales
    ndvi_values = [d['ndvi_mean'] for d in processed_data]
    avg_ndvi = sum(ndvi_values) / len(ndvi_values) if ndvi_values else 0
    
    health_counts = {}
    for data in processed_data:
        health = data['vegetation_health']
        health_counts[health] = health_counts.get(health, 0) + 1
    
    report = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'parcels_analyzed': len(processed_data),
        'average_ndvi': round(avg_ndvi, 2),
        'health_distribution': health_counts,
        'alerts_count': len(alerts) if alerts else 0,
        'critical_parcels': [
            d['poi_name'] for d in processed_data 
            if d['vegetation_health'] in ['faible', 'critique']
        ]
    }
    
    logger.info("=" * 60)
    logger.info("📊 RAPPORT SURVEILLANCE VÉGÉTATION")
    logger.info("=" * 60)
    logger.info(f"Date: {report['date']}")
    logger.info(f"Parcelles analysées: {report['parcels_analyzed']}")
    logger.info(f"NDVI moyen: {report['average_ndvi']}")
    logger.info(f"Distribution santé: {report['health_distribution']}")
    logger.info(f"Alertes: {report['alerts_count']}")
    if report['critical_parcels']:
        logger.warning(f"⚠️  Parcelles critiques: {', '.join(report['critical_parcels'])}")
    logger.info("=" * 60)
    
    # TODO: Envoyer le rapport par email
    # send_email_report(report)
    
    return report

# Configuration du DAG
default_args = {
    'owner': 'agrismart',
    'depends_on_past': False,
    'email': ['admin@agrismart.sn'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=10),
}

dag = DAG(
    'satellite_monitoring_pipeline',
    default_args=default_args,
    description='Pipeline de surveillance par satellite et analyse NDVI',
    schedule_interval='0 2 * * *',  # Tous les jours à 2h du matin
    start_date=days_ago(1),
    catchup=False,
    tags=['satellite', 'ndvi', 'monitoring', 'agrismart'],
)

# Définition des tâches
t1 = PythonOperator(
    task_id='get_active_parcels',
    python_callable=get_active_parcels,
    dag=dag,
)

t2 = PythonOperator(
    task_id='check_satellite_availability',
    python_callable=check_satellite_availability,
    dag=dag,
)

t3 = PythonOperator(
    task_id='download_and_process_images',
    python_callable=download_and_process_images,
    dag=dag,
)

t4 = PythonOperator(
    task_id='save_ndvi_to_database',
    python_callable=save_ndvi_to_database,
    dag=dag,
)

t5 = PythonOperator(
    task_id='generate_vegetation_alerts',
    python_callable=generate_vegetation_alerts,
    dag=dag,
)

t6 = PythonOperator(
    task_id='generate_ndvi_report',
    python_callable=generate_ndvi_report,
    dag=dag,
)

# Ordre d'exécution
t1 >> t2 >> t3 >> t4 >> t5 >> t6
