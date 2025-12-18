.PHONY: help install build up down logs shell test clean

help:
	@echo "Agrismart Africa - Commandes disponibles:"
	@echo ""
	@echo "  make install  - Installation complète"
	@echo "  make build    - Construire les images"
	@echo "  make up       - Démarrer les services"
	@echo "  make down     - Arrêter les services"
	@echo "  make logs     - Voir les logs"
	@echo "  make shell    - Shell dans le container API"
	@echo "  make test     - Exécuter les tests"
	@echo "  make clean    - Nettoyer tout"

install: build up
	@echo "✓ Installation terminée!"
	@echo "Accès:"
	@echo "  - Frontend: http://localhost:3000"
	@echo "  - API: http://localhost:8000/docs"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services démarrés!"

down:
	docker-compose down

logs:
	docker-compose logs -f

shell:
	docker-compose exec api bash

test:
	docker-compose exec api pytest

clean:
	docker-compose down -v
	docker system prune -f
