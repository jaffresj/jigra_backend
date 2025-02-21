"""
Module de tests unitaires pour la configuration de la base de données.

Ce module contient des tests pour vérifier la connexion, l'initialisation et la gestion des sessions
SQLAlchemy dans l'application.

## Fonctionnalités testées :
- ✅ Vérification de la connexion à la base de données.
- ✅ Vérification que `init_db()` crée bien les tables.
- ✅ Vérification que `get_db()` retourne une session SQLAlchemy valide.

## Tests :
- `test_database_connection` : Vérifie que la connexion à la base de données fonctionne correctement.
- `test_init_db` : Vérifie que `init_db()` crée bien les tables dans la base.
- `test_get_db` : Vérifie que `get_db()` retourne bien une session SQLAlchemy valide.
"""

from sqlalchemy import inspect

from app.database.config import engine, get_db, init_db


def test_database_connection():
    """
    Vérifie que la connexion à la base de données fonctionne.

    Ce test tente d'établir une connexion avec le moteur de base de données
    et s'assure qu'elle est bien fermée sans erreurs.

    :raises AssertionError: Si la connexion échoue.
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

    Ce test exécute la fonction d'initialisation et vérifie ensuite
    que des tables sont bien créées en interrogeant l'inspecteur SQLAlchemy.

    :raises AssertionError: Si la liste des tables est vide ou invalide.
    """
    init_db()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert isinstance(tables, list), "La base de données ne retourne pas une liste de tables."
    assert len(tables) > 0, "Aucune table n'a été créée dans la base de données."


def test_get_db(db_session):
    """
    Vérifie que `get_db()` retourne bien une session SQLAlchemy valide.

    Ce test récupère une session à partir de `get_db()` et s'assure
    qu'elle est bien instanciée et liée au moteur SQLAlchemy correct.

    :param db_session: Session SQLAlchemy de test fournie par pytest.
    :type db_session: Session
    :raises AssertionError: Si la session est `None` ou incorrectement liée.
    """
    db_generator = get_db()
    db = next(db_generator)
    assert db is not None, "La session de base de données ne doit pas être `None`."
    assert db.bind == engine, "La session doit être liée au bon moteur de base de données."
    db.close()
