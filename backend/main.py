from fastapi import FastAPI
from setup import router as setup_router
from fastapi.middleware.cors import CORSMiddleware
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Création de l'application FastAPI
app = FastAPI(
    title="AgriSmart Africa API",
    description="API pour la plateforme de gestion intelligente des exploitations agricoles",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://agrismart-frontend-r511.onrender.com",
        "http://localhost:5173",
        "http://localhost:80",
        "http://localhost:5173",
        "http://localhost:3000",
        ],  # En production, spécifiez les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import des routes
from routes import (
    auth,
    pois,
    weather,
    analytics,
    routes_api,
    data_ingestion
)

# Import des nouvelles routes (à créer)
try:
    from routes import crops
    app.include_router(crops.router, tags=["crops"])
    logger.info("✅ Routes Crops chargées")
except ImportError as e:
    logger.warning(f"⚠️  Routes Crops non disponibles: {e}")

try:
    from routes import observations
    app.include_router(observations.router, tags=["observations"])
    logger.info("✅ Routes Observations chargées")
except ImportError as e:
    logger.warning(f"⚠️  Routes Observations non disponibles: {e}")

try:
    from routes import satellite
    app.include_router(satellite.router, tags=["satellite"])
    logger.info("✅ Routes Satellite chargées")
except ImportError as e:
    logger.warning(f"⚠️  Routes Satellite non disponibles: {e}")

# Inclure les routes existantes
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(pois.router, tags=["pois"])
app.include_router(weather.router, prefix="/api/weather", tags=["weather"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(routes_api.router, prefix="/api/routes", tags=["routes"])
app.include_router(data_ingestion.router, tags=["data-ingestion"])
app.include_router(setup_router, tags=["setup"])

# Route racine
@app.get("/")
async def root():
    return {
        "message": "Bienvenue sur l'API AgriSmart Africa",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "operational"
    }

# Route de santé
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AgriSmart Africa API",
        "database": "connected"
    }

# Route d'information sur l'API
@app.get("/api/info")
async def api_info():
    return {
        "name": "AgriSmart Africa API",
        "version": "1.0.0",
        "description": "Plateforme de gestion intelligente des exploitations agricoles",
        "features": [
            "Authentification JWT",
            "Gestion des parcelles (POIs)",
            "Suivi des cultures",
            "Observations terrain",
            "Données satellites et NDVI",
            "Prévisions météo",
            "Analyses spatiales",
            "Calcul d'itinéraires",
            "Ingestion de données automatisée"
        ],
        "endpoints": {
            "auth": "/api/auth",
            "pois": "/api/pois",
            "crops": "/api/crops",
            "observations": "/api/observations",
            "satellite": "/api/satellite",
            "weather": "/api/weather",
            "analytics": "/api/analytics",
            "routes": "/api/routes",
            "data_ingestion": "/api/data-ingestion"
        }
    }

# Événement de démarrage
@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Démarrage de l'API AgriSmart Africa...")
    logger.info("📊 Base de données: PostgreSQL + PostGIS")
    logger.info("🗺️  Fonctionnalités géospatiales: Activées")
    logger.info("🌐 Documentation disponible sur: /docs")

# Événement d'arrêt
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 Arrêt de l'API AgriSmart Africa...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )