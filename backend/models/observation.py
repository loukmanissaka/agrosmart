from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from .database import Base

class Observation(Base):
    __tablename__ = "observations"
    
    id = Column(Integer, primary_key=True, index=True)
    crop_id = Column(Integer, ForeignKey('crops.id'), nullable=False, index=True)
    poi_id = Column(Integer, ForeignKey('pois.id'), nullable=False, index=True)
    
    # Type d'observation
    observation_type = Column(String(50), nullable=False, index=True)
    # Types: croissance, maladie, ravageur, irrigation, fertilisation, 
    #        météo, récolte, autre
    
    # Détails de l'observation
    title = Column(String(200))
    description = Column(Text, nullable=False)
    severity = Column(String(20))  # faible, moyen, élevé, critique
    
    # Recommandations et actions
    recommendations = Column(Text)
    action_taken = Column(Text)
    action_date = Column(DateTime(timezone=True))
    
    # Localisation précise (dans la parcelle)
    location = Column(Geometry('POINT', srid=4326))
    
    # Média
    image_url = Column(String(500))
    image_urls = Column(Text)  # JSON array pour plusieurs images
    
    # Conditions au moment de l'observation
    temperature_celsius = Column(Float)
    humidity_percent = Column(Float)
    weather_condition = Column(String(50))
    
    # Statut et résolution
    status = Column(String(20), default="ouverte", index=True)  
    # ouverte, en_cours, résolue, fermée
    resolved_at = Column(DateTime(timezone=True))
    resolution_notes = Column(Text)
    
    # Tags pour recherche rapide
    tags = Column(Text)  # JSON array: ["maladie_fongique", "urgent", etc.]
    
    # Impact estimé
    estimated_loss_percent = Column(Float)  # pourcentage de perte estimé
    affected_area_hectares = Column(Float)
    
    # Métadonnées
    observer_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Validation par expert
    is_verified = Column(Boolean, default=False)
    verified_by = Column(Integer, ForeignKey('users.id'))
    verified_at = Column(DateTime(timezone=True))
    
    # Relations (optionnel)
    # crop = relationship("Crop", back_populates="observations")
    # observer = relationship("User", foreign_keys=[observer_id])
