"""
Module de configuration de la base de données.

Ce module configure SQLAlchemy avec une base de données SQLite et fournit
les fonctions nécessaires pour gérer les sessions et l'initialisation de la base.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.utils.config import settings

# Création du moteur SQLAlchemy

if settings.APP_ENV == "test":
    db_url = settings.TEST_DATABASE_URL
else:
    db_url = settings.DATABASE_URL

engine = create_engine(db_url, connect_args={"check_same_thread": False})

# Création de la session locale
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles SQLAlchemy
Base = declarative_base()


def get_db():
    """
    Génère une session de base de données.

    Cette fonction fournit une session SQLAlchemy en utilisant un générateur
    pour assurer la bonne gestion des connexions.

    :yield: Une instance de session SQLAlchemy.
    :rtype: sqlalchemy.orm.Session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialise la base de données.

    Cette fonction crée les tables définies dans les modèles SQLAlchemy
    si elles n'existent pas encore.

    :return: None
    """
    print("📌 Initialisation de la base de données...")
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données créée avec succès !")
