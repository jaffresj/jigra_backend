"""
Configuration des tests pour Pytest.

Ce fichier configure une base de données SQLite de test et fournit
une session SQLAlchemy utilisable dans les tests.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.config import Base

# URL de connexion à la base de données de test
TEST_DATABASE_URL = "sqlite:///./test.sqlite"

# Création d'un moteur de base de données spécifique aux tests
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})

# Création d'une session de base de données dédiée aux tests
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session")
def setup_database():
    """
    Fixture pour initialiser la base de données de test.

    - Crée les tables nécessaires avant d'exécuter les tests.
    - Supprime la base de données après les tests.

    :yield: None
    """
    print("\n📌 Création de la base de données de test...")
    Base.metadata.create_all(bind=test_engine)  # Création des tables de test
    yield
    print("\n🗑️ Suppression de la base de données de test...")
    Base.metadata.drop_all(bind=test_engine)  # Suppression après les tests


@pytest.fixture(scope="function")
def db_session(setup_database):
    """
    Fixture pour fournir une session SQLAlchemy de test.

    - Ouvre une nouvelle session pour chaque test.
    - Nettoie les changements après chaque test.

    :yield: Session de test SQLAlchemy.
    :rtype: sqlalchemy.orm.Session
    """
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def override_get_db(db_session):
    """
    Fixture pour remplacer la dépendance `get_db` par une session de test.

    Cette fixture permet d'injecter la base de données de test
    dans les endpoints FastAPI.

    :param db_session: Session de base de données de test.
    :type db_session: sqlalchemy.orm.Session
    :yield: Fonction retournant la session de test.
    :rtype: function
    """

    def _get_test_db():
        yield db_session

    return _get_test_db
