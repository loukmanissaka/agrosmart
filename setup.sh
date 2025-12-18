#!/bin/bash

echo "🌍 Agrismart Africa - Installation"
echo "===================================="

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Installez Docker d'abord."
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé."
    exit 1
fi

echo "✓ Docker et Docker Compose détectés"

# Create .env if not exists
if [ ! -f .env ]; then
    echo "📝 Création du fichier .env..."
    cat > .env << EOF
POSTGRES_PASSWORD=$(openssl rand -base64 32)
SECRET_KEY=$(openssl rand -base64 32)
ENVIRONMENT=development
DEBUG=True
EOF
    echo "✓ Fichier .env créé"
fi

# Build containers
echo "🔨 Construction des conteneurs..."
docker-compose build

# Start services
echo "🚀 Démarrage des services..."
docker-compose up -d

# Wait for database
echo "⏳ Attente de la base de données..."
sleep 10

# Run migrations
echo "📊 Création des tables..."
docker-compose exec -T api python -c "
from models.database import Base, engine
Base.metadata.create_all(bind=engine)
print('Tables créées!')
"

# Create admin user
echo "👤 Création de l'utilisateur admin..."
docker-compose exec -T api python scripts/create_admin.py

# Seed data
echo "🌱 Insertion de données de test..."
docker-compose exec -T api python scripts/seed_data.py

echo ""
echo "✅ Installation terminée!"
echo ""
echo "🌐 Accès aux services:"
echo "  - Frontend: http://localhost:3000"
echo "  - API: http://localhost:8000"
echo "  - Documentation API: http://localhost:8000/docs"
echo ""
echo "🔑 Identifiants admin:"
echo "  - Username: admin"
echo "  - Password: admin123"
echo ""
echo "📝 Commandes utiles:"
echo "  - make logs   : Voir les logs"
echo "  - make down   : Arrêter les services"
echo "  - make shell  : Shell dans le conteneur"
echo ""