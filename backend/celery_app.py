from celery import Celery

celery = Celery(
    'agrismart',
    broker='redis://redis:6379/0',
    backend='db+postgresql://agrismart_user:password@postgres:5432/airflow_db'
)

@celery.task
def test_task():
    print("Celery is running correctly!")
