from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from .database import Base

class SatelliteData(Base):
    __tablename__ = "satellite_data"
    
    id = Column(Integer, primary_key=True, index=True)
    poi_id = Column(Integer, ForeignKey('pois.id'), nullable=False, index=True)
    crop_id = Column(Integer, ForeignKey('crops.id'), index=True)
    
    # Informations sur l'image
    satellite_source = Column(String(50), nullable=False)  # Sentinel-2, Landsat-8, etc.
    scene_id = Column(String(100), unique=True, index=True)
    acquisition_date = Column(Date, nullable=False, index=True)
    acquisition_time = Column(DateTime(timezone=True))
    
    # Couverture nuageuse
    cloud_coverage_percent = Column(Float, nullable=False, index=True)
    
    # Indices de végétation - Statistiques
    ndvi_mean = Column(Float)  # Normalized Difference Vegetation Index
    ndvi_min = Column(Float)
    ndvi_max = Column(Float)
    ndvi_std = Column(Float)  # écart-type
    
    ndwi_mean = Column(Float)  # Normalized Difference Water Index
    ndwi_min = Column(Float)
    ndwi_max = Column(Float)
    
    evi_mean = Column(Float)   # Enhanced Vegetation Index
    evi_min = Column(Float)
    evi_max = Column(Float)
    
    savi_mean = Column(Float)  # Soil Adjusted Vegetation Index
    ndmi_mean = Column(Float)  # Normalized Difference Moisture Index
    
    # Interprétation automatique
    vegetation_health = Column(String(20), index=True)  
    # excellent, bon, moyen, faible, critique
    
    water_stress_level = Column(String(20))  # faible, moyen, élevé
    soil_moisture_status = Column(String(20))  # sec, normal, humide, saturé
    
    # Alertes automatiques
    has_alert = Column(Boolean, default=False, index=True)
    alert_type = Column(String(50))  # stress_hydrique, maladie_suspectée, etc.
    alert_severity = Column(String(20))
    alert_message = Column(Text)
    
    # Comparaison temporelle
    ndvi_change_percent = Column(Float)  # changement vs acquisition précédente
    trend = Column(String(20))  # croissant, stable, décroissant
    
    # URLs des images et produits
    image_url_thumbnail = Column(String(500))
    image_url_rgb = Column(String(500))
    image_url_ndvi = Column(String(500))
    image_url_ndwi = Column(String(500))
    image_url_raw = Column(String(500))
    
    # Géométrie de la zone couverte
    coverage_geometry = Column(Geometry('POLYGON', srid=4326))
    
    # Qualité et métadonnées
    processing_level = Column(String(20))  # L1C, L2A, etc.
    processing_date = Column(DateTime(timezone=True))
    data_quality_score = Column(Float)  # 0-100
    
    # Statistiques supplémentaires
    histogram_data = Column(Text)  # JSON: distribution des valeurs NDVI
    zonal_statistics = Column(Text)  # JSON: stats par zone dans la parcelle
    
    # Métadonnées
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(Integer, ForeignKey('users.id'))
    
    # Flags
    is_processed = Column(Boolean, default=False, index=True)
    is_validated = Column(Boolean, default=False)
    
    # Notes
    notes = Column(Text)
    
    # Relations (optionnel)
    # poi = relationship("POI", back_populates="satellite_data")
    # crop = relationship("Crop", back_populates="satellite_data")


class SatelliteRequest(Base):
    """
    Suivi des requêtes de téléchargement d'images satellites
    """
    __tablename__ = "satellite_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    poi_id = Column(Integer, ForeignKey('pois.id'), nullable=False, index=True)
    
    # Paramètres de la requête
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    max_cloud_coverage = Column(Float, default=30.0)
    satellite_source = Column(String(50))
    
    # Statut de la requête
    status = Column(String(20), default="pending", index=True)  
    # pending, processing, completed, failed
    
    progress_percent = Column(Float, default=0)
    
    # Résultats
    images_found = Column(Integer, default=0)
    images_downloaded = Column(Integer, default=0)
    error_message = Column(Text)
    
    # Celery task ID
    task_id = Column(String(100), index=True)
    
    # Métadonnées
    requested_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    requested_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relations
    # poi = relationship("POI")
    # requester = relationship("User")
