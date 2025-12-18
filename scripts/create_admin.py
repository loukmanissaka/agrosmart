#!/usr/bin/env python3
"""
Script pour créer un utilisateur administrateur
Usage: python create_admin.py
"""

import sys
import os
from getpass import getpass

# Ajouter le chemin parent pour les imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.main import SessionLocal, User, get_password_hash

def create_admin():
    print("\n🔐 Création d'un compte administrateur\n")
    
    username = input("Nom d'utilisateur: ")
    email = input("Email: ")
    password = getpass("Mot de passe: ")
    password_confirm = getpass("Confirmer le mot de passe: ")
    
    if password != password_confirm:
        print("❌ Les mots de passe ne correspondent pas")
        return
    
    full_name = input("Nom complet (optionnel): ") or None
    organization = input("Organisation (optionnel): ") or None
    
    db = SessionLocal()
    try:
        # Vérifier si l'utilisateur existe
        existing = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing:
            print("❌ Utilisateur ou email déjà existant")
            return
        
        # Créer l'admin
        admin = User(
            username=username,
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            organization=organization,
            role='admin',
            is_active=True
        )
        
        db.add(admin)
        db.commit()
        
        print(f"\n✅ Administrateur créé avec succès!")
        print(f"   Username: {username}")
        print(f"   Email: {email}")
        print(f"   Role: admin\n")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
