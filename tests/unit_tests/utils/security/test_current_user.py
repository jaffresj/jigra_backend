"""
Module de tests unitaires pour la gestion des utilisateurs et de l'authentification.

Ce module teste les fonctionnalités liées aux tokens JWT et à l'authentification des utilisateurs.
Il vérifie la génération, la validation et le décodage des tokens ainsi que l'extraction des utilisateurs
à partir d'un token.

## Fonctionnalités testées :
- ✅ Création et validation d'un token JWT valide.
- ✅ Gestion des erreurs avec un token invalide, expiré ou avec un utilisateur inexistant.
- ✅ Vérification de l'authentification de l'utilisateur via `current_user`.

## Tests :
- `test_current_user_valid_token` : Vérifie qu'un utilisateur authentifié peut être récupéré avec un token valide.
- `test_current_user_invalid_token` : Vérifie qu'un token invalide entraîne une erreur 401.
- `test_current_user_expired_token` : Vérifie qu'un token expiré entraîne une erreur 401.
- `test_current_user_no_user_in_db` : Vérifie qu'un token valide mais sans utilisateur associé en base
 entraîne une erreur 404.
"""

from datetime import timedelta
from unittest.mock import MagicMock

import jwt
import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.utils.config import settings
from app.utils.security import create_access_token, current_user


@pytest.fixture
def db_session():
    """
    Mock d'une session SQLAlchemy pour simuler la base de données.

    :return: Une instance simulée de Session SQLAlchemy.
    :rtype: MagicMock
    """
    return MagicMock(spec=Session)


@pytest.fixture
def test_user():
    """
    Crée un utilisateur fictif pour les tests.

    :return: Un objet utilisateur simulé.
    :rtype: User
    """
    return User(
        id=1, prenom="Test", nom="User", mail="test@example.com", mot_de_passe="hashed_password"
    )


@pytest.fixture
def valid_token(test_user):
    """
    Génère un token JWT valide pour un utilisateur fictif.

    :param test_user: L'utilisateur pour lequel générer le token.
    :type test_user: User
    :return: Un token JWT valide.
    :rtype: str
    """
    return create_access_token(data={"sub": test_user.mail})


@pytest.fixture
def invalid_token():
    """
    Génère un token JWT invalide avec une clé incorrecte.

    :return: Un token JWT invalide.
    :rtype: str
    """
    return jwt.encode({"sub": "fake@example.com"}, "wrong_secret", algorithm=settings.ALGORITHM)


@pytest.fixture
def expired_token(test_user):
    """
    Génère un token JWT expiré.

    :param test_user: L'utilisateur pour lequel générer le token.
    :type test_user: User
    :return: Un token JWT expiré.
    :rtype: str
    """
    return create_access_token(
        data={"sub": test_user.mail}, expires_delta=timedelta(minutes=-1)  # Expiration passée
    )


def test_current_user_valid_token(db_session, test_user, valid_token):
    """
    Vérifie que `current_user` retourne bien l'utilisateur avec un token valide.

    :param db_session: Mock de la session SQLAlchemy.
    :param test_user: Utilisateur fictif.
    :param valid_token: Token JWT valide.
    """
    db_session.query().filter().first.return_value = test_user

    user = current_user(token=valid_token, db=db_session)

    assert user == test_user
    assert user.mail == "test@example.com"


def test_current_user_invalid_token(db_session, invalid_token):
    """
    Vérifie que `current_user` lève une erreur 401 avec un token invalide.

    :param db_session: Mock de la session SQLAlchemy.
    :param invalid_token: Token JWT invalide.
    :raises HTTPException: Erreur 401 "Invalid token".
    """
    with pytest.raises(HTTPException) as exc_info:
        current_user(token=invalid_token, db=db_session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid token"


def test_current_user_expired_token(db_session, expired_token):
    """
    Vérifie que `current_user` lève une erreur 401 avec un token expiré.

    :param db_session: Mock de la session SQLAlchemy.
    :param expired_token: Token JWT expiré.
    :raises HTTPException: Erreur 401 "Invalid token".
    """
    with pytest.raises(HTTPException) as exc_info:
        current_user(token=expired_token, db=db_session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid token"


def test_current_user_no_user_in_db(db_session, valid_token):
    """
    Vérifie que `current_user` lève une erreur 404 si l'utilisateur n'existe pas en base.

    :param db_session: Mock de la session SQLAlchemy.
    :param valid_token: Token JWT valide.
    :raises HTTPException: Erreur 404 "User not found".
    """
    db_session.query().filter().first.return_value = None  # Aucun utilisateur trouvé

    with pytest.raises(HTTPException) as exc_info:
        current_user(token=valid_token, db=db_session)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "User not found"
