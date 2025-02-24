"""
Configuration des tests pour Pytest.

Ce fichier configure une base de données SQLite de test et fournit
une session SQLAlchemy utilisable dans les tests.
"""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.database.config import Base, get_db, SessionLocal, engine
from app.main import app
from app.models import User
from app.utils.security import current_user, hash_password

# Définir la variable d'environnement APP_ENV à "test"
TEST_DB_FILENAME = "test_db.sqlite"
TEST_DB_PATH = os.path.join(os.getcwd(), TEST_DB_FILENAME)
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"
os.environ["TEST_DATABASE_URL"] = TEST_DATABASE_URL
os.environ["APP_ENV"] = "test"


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db():
    yield
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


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


@pytest.fixture(autouse=True)
def override_current_user(client, db_session):
    """
    Override la dépendance `current_user` avec un utilisateur factice (id=1).

    Cet utilisateur est utilisé comme administrateur potentiel pour les tests.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    """
    dummy_user = User(
        id=1, nom="Test", prenom="User", mail="test@example.com", mot_de_passe="hashed"
    )
    db_session.add(dummy_user)
    db_session.commit()
    client.app.dependency_overrides[current_user] = lambda: dummy_user
    yield
    client.app.dependency_overrides.pop(current_user, None)


@pytest.fixture
def fake_user(db_session: Session):
    """Crée un utilisateur de test."""
    db_session.query(User).filter(User.mail == "test@example.com").delete()
    db_session.commit()

    user = User(
        nom="Test",
        prenom="User",
        mail="test@example.com",
        mot_de_passe=hash_password("oldpassword"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def fake_user_with_unverified_content(db_session: Session):
    """Crée un utilisateur de test."""
    db_session.query(User).filter(User.mail == "test@example.com").delete()
    db_session.commit()

    user = User(
        nom="Test",
        prenom="User",
        mail="test@example.com",
        mot_de_passe="hashedpassword",  # Pour ce test, le contenu n'est pas vérifié
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user
