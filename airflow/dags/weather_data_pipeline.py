"""
DAG Airflow pour la collecte automatique de données météorologiques
Fréquence : Toutes les 6 heures
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
import requests
import logging
import os

# Configuration
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', 'votre_clé_api')
API_BASE_URL = os.getenv('API_BASE_URL', 'http://agrismart_api:8000')

# Coordonnées des régions du Sénégal
SENEGAL_REGIONS = {
    'Dakar': {'lat': 14.7167, 'lon': -17.4677},
    'Thiès': {'lat': 14.7890, 'lon': -16.9335},
    'Kaolack': {'lat': 14.1520, 'lon': -16.0736},
    'Saint-Louis': {'lat': 16.0177, 'lon': -16.4889},
    'Ziguinchor': {'lat': 12.5833, 'lon': -16.2667},
    'Diourbel': {'lat': 14.6552, 'lon': -16.2333},
    'Louga': {'lat': 15.6167, 'lon': -16.2167},
    'Tambacounda': {'lat': 13.7710, 'lon': -13.6681},
    'Kolda': {'lat': 12.8944, 'lon': -14.9500},
    'Matam': {'lat': 15.6558, 'lon': -13.2553},
    'Kaffrine': {'lat': 14.1067, 'lon': -15.5508},
    'Kédougou': {'lat': 12.5569, 'lon': -12.1750},
    'Sédhiou': {'lat': 12.7081, 'lon': -15.5569},
    'Fatick': {'lat': 14.3389, 'lon': -16.4111}
}

logger = logging.getLogger(__name__)

def fetch_weather_data(**context):
    """
    Récupérer les données météo pour toutes les régions
    """
    logger.info("🌤️  Début de la collecte des données météo...")
    
    weather_data = []
    
    for region, coords in SENEGAL_REGIONS.items():
        try:
            # Appel API OpenWeatherMap
            url = f"https://api.openweathermap.org/data/2.5/forecast"
            params = {
                'lat': coords['lat'],
                'lon': coords['lon'],
                'appid': OPENWEATHER_API_KEY,
                'units': 'metric',
                'cnt': 40  # 5 jours de prévisions (toutes les 3h)
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                weather_data.append({
                    'region': region,
                    'data': data,
                    'coords': coords
                })
                logger.info(f"✅ Données récupérées pour {region}")
            else:
                logger.error(f"❌ Erreur API pour {region}: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération pour {region}: {e}")
    
    # Stocker les données dans XCom pour la prochaine tâche
    context['task_instance'].xcom_push(key='weather_data', value=weather_data)
    
    logger.info(f"📊 {len(weather_data)} régions traitées")
    return len(weather_data)

def transform_weather_data(**context):
    """
    Transformer les données météo au format de l'API
    """
    logger.info("🔄 Transformation des données...")
    
    # Récupérer les données de la tâche précédente
    weather_data = context['task_instance'].xcom_pull(
        key='weather_data', 
        task_ids='fetch_weather_data'
    )
    
    if not weather_data:
        logger.warning("⚠️  Aucune donnée à transformer")
        return 0
    
    transformed_data = []
    
    for region_data in weather_data:
        region = region_data['region']
        forecasts = region_data['data'].get('list', [])
        
        for forecast in forecasts:
            try:
                # Extraire les données pertinentes
                item = {
                    'region': region,
                    'temperature_celsius': forecast['main']['temp'],
                    'humidity_percent': forecast['main']['humidity'],
                    'rainfall_mm': forecast.get('rain', {}).get('3h', 0),
                    'wind_speed_kmh': forecast['wind']['speed'] * 3.6,  # m/s -> km/h
                    'pressure_hpa': forecast['main']['pressure'],
                    'weather_condition': forecast['weather'][0]['main'],
                    'weather_description': forecast['weather'][0]['description'],
                    'clouds_percent': forecast['clouds']['all'],
                    'forecast_date': forecast['dt_txt'],
                    'latitude': region_data['coords']['lat'],
                    'longitude': region_data['coords']['lon']
                }
                transformed_data.append(item)
                
            except Exception as e:
                logger.error(f"Erreur transformation pour {region}: {e}")
    
    # Stocker les données transformées
    context['task_instance'].xcom_push(key='transformed_data', value=transformed_data)
    
    logger.info(f"✅ {len(transformed_data)} prévisions transformées")
    return len(transformed_data)

def load_to_database(**context):
    """
    Charger les données dans la base de données via l'API
    """
    logger.info("💾 Chargement des données dans la base...")
    
    # Récupérer les données transformées
    transformed_data = context['task_instance'].xcom_pull(
        key='transformed_data',
        task_ids='transform_weather_data'
    )
    
    if not transformed_data:
        logger.warning("⚠️  Aucune donnée à charger")
        return 0
    
    # Grouper par région pour trouver/créer les POIs correspondants
    success_count = 0
    error_count = 0
    
    # D'abord, obtenir un token d'authentification (à adapter selon votre système)
    # auth_token = get_api_token()
    
    for data in transformed_data:
        try:
            # Option 1: Trouver le POI correspondant à la région
            # region_poi = get_region_poi(data['region'])
            
            # Option 2: Pour simplifier, on peut logger les données
            logger.info(f"📍 {data['region']}: {data['temperature_celsius']}°C, "
                       f"{data['rainfall_mm']}mm, {data['humidity_percent']}%")
            
            # Option 3: Insérer directement dans la base (à implémenter)
            # response = requests.post(
            #     f"{API_BASE_URL}/api/weather/",
            #     json=data,
            #     headers={'Authorization': f'Bearer {auth_token}'}
            # )
            
            success_count += 1
            
        except Exception as e:
            logger.error(f"Erreur chargement: {e}")
            error_count += 1
    
    logger.info(f"✅ Chargement terminé: {success_count} succès, {error_count} erreurs")
    return success_count

def send_alerts(**context):
    """
    Envoyer des alertes si nécessaire (pluie, température extrême, etc.)
    """
    logger.info("🔔 Vérification des alertes...")
    
    transformed_data = context['task_instance'].xcom_pull(
        key='transformed_data',
        task_ids='transform_weather_data'
    )
    
    if not transformed_data:
        return 0
    
    alerts = []
    
    for data in transformed_data:
        # Alerte température élevée
        if data['temperature_celsius'] > 38:
            alerts.append({
                'type': 'température_élevée',
                'region': data['region'],
                'message': f"Température élevée prévue: {data['temperature_celsius']}°C",
                'severity': 'warning'
            })
        
        # Alerte pluie importante
        if data['rainfall_mm'] > 20:
            alerts.append({
                'type': 'pluie_forte',
                'region': data['region'],
                'message': f"Forte pluie prévue: {data['rainfall_mm']}mm",
                'severity': 'info'
            })
        
        # Alerte vent fort
        if data['wind_speed_kmh'] > 50:
            alerts.append({
                'type': 'vent_fort',
                'region': data['region'],
                'message': f"Vent fort prévu: {data['wind_speed_kmh']}km/h",
                'severity': 'warning'
            })
    
    if alerts:
        logger.info(f"⚠️  {len(alerts)} alertes détectées")
        for alert in alerts[:5]:  # Afficher les 5 premières
            logger.warning(f"🚨 {alert['region']}: {alert['message']}")
        
        # TODO: Envoyer les alertes par email/SMS/notification
        # send_email_alerts(alerts)
        # send_sms_alerts(alerts)
    else:
        logger.info("✅ Aucune alerte à signaler")
    
    return len(alerts)

# Configuration du DAG
default_args = {
    'owner': 'agrismart',
    'depends_on_past': False,
    'email': ['admin@agrismart.sn'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'weather_data_pipeline',
    default_args=default_args,
    description='Pipeline de collecte et traitement des données météo',
    schedule_interval='0 */6 * * *',  # Toutes les 6 heures
    start_date=days_ago(1),
    catchup=False,
    tags=['weather', 'data-collection', 'agrismart'],
)

# Définition des tâches
task_fetch = PythonOperator(
    task_id='fetch_weather_data',
    python_callable=fetch_weather_data,
    dag=dag,
)

task_transform = PythonOperator(
    task_id='transform_weather_data',
    python_callable=transform_weather_data,
    dag=dag,
)

task_load = PythonOperator(
    task_id='load_to_database',
    python_callable=load_to_database,
    dag=dag,
)

task_alerts = PythonOperator(
    task_id='send_alerts',
    python_callable=send_alerts,
    dag=dag,
)

# Définir l'ordre d'exécution
task_fetch >> task_transform >> task_load >> task_alerts
