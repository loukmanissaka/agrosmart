from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import os

default_args = {
    'owner': 'agrismart',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'data_ingestion',
    default_args=default_args,
    description='DAG pour l\'ingestion de données agricoles',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['agrismart', 'data-ingestion']
)

def trigger_data_ingestion():
    """
    Appelle l'API pour déclencher l'ingestion de données
    """
    api_url = os.getenv('API_URL', 'http://agrismart_api:8000')
    
    try:
        print(f"Calling API at {api_url}/api/data-ingestion/trigger")
        response = requests.post(
            f'{api_url}/api/data-ingestion/trigger',
            json={
                'source': 'weather',
                'region': 'all',
                'force_refresh': False
            },
            timeout=300
        )
        
        response.raise_for_status()
        result = response.json()
        
        print(f"Data ingestion successful: {result}")
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"Error calling API: {str(e)}")
        raise

def check_ingestion_status():
    """
    Vérifie le statut de l'ingestion
    """
    api_url = os.getenv('API_URL', 'http://agrismart_api:8000')
    
    try:
        response = requests.get(f'{api_url}/api/data-ingestion/status')
        response.raise_for_status()
        
        status = response.json()
        print(f"Ingestion status: {status}")
        return status
        
    except requests.exceptions.RequestException as e:
        print(f"Error checking status: {str(e)}")
        raise

# Définition des tâches
task_trigger = PythonOperator(
    task_id='trigger_data_ingestion',
    python_callable=trigger_data_ingestion,
    dag=dag,
)

task_check_status = PythonOperator(
    task_id='check_ingestion_status',
    python_callable=check_ingestion_status,
    dag=dag,
)

# Définir l'ordre d'exécution
task_trigger >> task_check_status