# backend/routes/__init__.py
from . import auth
from . import pois
from . import weather
from . import routes_api
from . import analytics
from . import data_ingestion
from . import crops  # ✅ AJOUTER
from . import observations  # ✅ AJOUTER
from . import satellite  # ✅ AJOUTER

__all__ = [
    'auth',
    'pois',
    'weather',
    'routes_api',
    'analytics',
    'data_ingestion',
    'crops',
    'observations',
    'satellite',
]