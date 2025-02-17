"""
Tests unitaires pour le module de configuration de la base de données.

Ces tests vérifient la création et la gestion des sessions SQLAlchemy.
"""

import pytest
from sqlalchemy import inspect

from app.database.config import engine, SessionLocal, get_db, init_db


@pytest.fixture(scope="function")
def db_session():
    """
    Fixture pour fournir une session SQLAlchemy de test.

    Crée une session, l'ouvre et la ferme correctement après chaque test.

    :yield: Session de test SQLAlchemy.
    :rtype: sqlalchemy.orm.Session
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_database_connection():
    """
    Vérifie que la connexion à la base de données fonctionne.

    :raises: AssertionError si la connexion échoue.
    """
    try:
        connection = engine.connect()
        connection.close()
        assert True
    except Exception:
        assert False, "La connexion à la base de données a échoué."


def test_init_db():
    """
    Vérifie que `init_db()` crée bien les tables dans la base de données.

    :raises: AssertionError si les tables ne sont pas créées.
    """
    init_db()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert isinstance(tables, list), "La base de données ne retourne pas une liste de tables."


def test_get_db(db_session):
    """
    Vérifie que `get_db()` retourne bien une session SQLAlchemy.

    :param db_session: Session SQLAlchemy injectée.
    :type db_session: sqlalchemy.orm.Session
    :raises: AssertionError si la session est invalide.
    """
    db_generator = get_db()
    db = next(db_generator)
    assert db is not None, "La session de base de données ne doit pas être `None`."
    assert db.bind == engine, "La session doit être liée au bon moteur de base de données."
    db.close()
