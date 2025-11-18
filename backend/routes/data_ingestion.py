from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/data-ingestion", tags=["data-ingestion"])

class IngestionRequest(BaseModel):
    source: str
    region: str
    force_refresh: bool = False

# Stockage temporaire du statut
ingestion_status = {
    "status": "idle",
    "last_run": None,
    "message": "No ingestion run yet"
}

async def run_data_ingestion(source: str, region: str, force_refresh: bool):
    """
    Fonction pour exécuter l'ingestion de données en arrière-plan
    """
    global ingestion_status
    
    try:
        ingestion_status["status"] = "running"
        ingestion_status["message"] = f"Ingesting data from {source} for region {region}"
        
        logger.info(f"Starting data ingestion: source={source}, region={region}")
        
        # Ajoutez votre logique d'ingestion ici
        import asyncio
        await asyncio.sleep(2)
        
        ingestion_status["status"] = "completed"
        ingestion_status["last_run"] = datetime.utcnow().isoformat()
        ingestion_status["message"] = f"Successfully ingested data from {source}"
        
        logger.info("Data ingestion completed successfully")
        
    except Exception as e:
        ingestion_status["status"] = "failed"
        ingestion_status["message"] = f"Error: {str(e)}"
        logger.error(f"Data ingestion failed: {str(e)}")

@router.post("/trigger")
async def trigger_ingestion(
    request: IngestionRequest,
    background_tasks: BackgroundTasks
):
    """
    Déclenche une tâche d'ingestion de données
    """
    if ingestion_status["status"] == "running":
        raise HTTPException(
            status_code=409,
            detail="An ingestion task is already running"
        )
    
    background_tasks.add_task(
        run_data_ingestion,
        request.source,
        request.region,
        request.force_refresh
    )
    
    return {
        "message": "Data ingestion task started",
        "source": request.source,
        "region": request.region
    }

@router.get("/status")
async def get_ingestion_status():
    """
    Récupère le statut de l'ingestion de données
    """
    return ingestion_status
