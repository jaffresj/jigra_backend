"""
Configuration des tests pour Pytest.

Ce fichier configure une base de données SQLite de test et fournit
une session SQLAlchemy utilisable dans les tests.
"""

import os
import pytest
from fastapi.testclient import TestClient
from app.database.config import Base, get_db, SessionLocal, engine
from app.main import app

# Définir la variable d'environnement APP_ENV à "test"
os.environ["APP_ENV"] = "test"


@pytest.fixture(scope="function")
def setup_database():
    """
    Fixture pour initialiser la base de données de test avant chaque test.
    """
    print("\n📌 Création de la base de données de test...")
    Base.metadata.create_all(bind=engine)  # Création des tables de test
    yield
    print("\n🗑️ Suppression de la base de données de test...")
    Base.metadata.drop_all(bind=engine)  # Suppression après chaque test


@pytest.fixture(scope="function")
def db_session(setup_database):
    """
    Fixture pour fournir une session SQLAlchemy de test.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def override_get_db(db_session):
    """
    Fixture pour remplacer la dépendance `get_db` par une session de test.
    """

    def _get_test_db():
        yield db_session

    return _get_test_db


@pytest.fixture(autouse=True)
def override_dependency(override_get_db):
    """
    Remplace automatiquement la dépendance get_db dans l'application
    par la session de test.
    """
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def client():
    """
    Fixture pour fournir un TestClient de FastAPI pour toute la session de tests.
    """
    with TestClient(app) as client:
        yield client
