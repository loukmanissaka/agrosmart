from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class Crop(Base):
    __tablename__ = "crops"
    
    id = Column(Integer, primary_key=True, index=True)
    poi_id = Column(Integer, ForeignKey('pois.id'), nullable=False, index=True)
    crop_type = Column(String(100), nullable=False, index=True)  # maïs, riz, tomate, etc.
    variety = Column(String(100))  # variété spécifique
    
    # Dates importantes
    planting_date = Column(Date, nullable=False, index=True)
    expected_harvest_date = Column(Date, nullable=False)
    actual_harvest_date = Column(Date)
    
    # Surfaces et rendements
    surface_hectares = Column(Float, nullable=False)
    expected_yield_tonnes = Column(Float)
    actual_yield_tonnes = Column(Float)
    
    # Pratiques agricoles
    irrigation_type = Column(String(50))  # goutte-à-goutte, aspersion, pluvial
    fertilizer_program = Column(Text)  # JSON ou texte décrivant le programme
    pesticide_program = Column(Text)
    
    # Statut
    status = Column(String(20), default="planifié", index=True)  
    # planifié, en_cours, récolté, abandonné
    
    # Coûts et revenus
    seed_cost = Column(Float)
    fertilizer_cost = Column(Float)
    labor_cost = Column(Float)
    other_costs = Column(Float)
    revenue = Column(Float)
    
    # Notes et observations
    notes = Column(Text)
    
    # Métadonnées
    created_by = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Saison agricole
    season = Column(String(20), index=True)  # 2024-2025, etc.
    
    # Relations (optionnel, à décommenter si vous utilisez les relationships)
    # poi = relationship("POI", back_populates="crops")
    # observations = relationship("Observation", back_populates="crop")
