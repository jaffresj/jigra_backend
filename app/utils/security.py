# utils/security.py

"""
Module de gestion de la sécurité et de l'authentification.

Ce module fournit des fonctions pour gérer l'authentification des utilisateurs à l'aide de JWT
et le hachage des mots de passe, ainsi qu'une dépendance FastAPI pour récupérer l'utilisateur actuel.
"""

from datetime import datetime, timedelta
from typing import Optional

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.user import User
from app.utils.config import settings

# Gestion du hachage des mots de passe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Système OAuth2 pour récupérer le token JWT dans les requêtes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    """
    Hache un mot de passe en utilisant bcrypt.

    :param password: Mot de passe en clair.
    :type password: str
    :return: Mot de passe haché.
    :rtype: str
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Vérifie si un mot de passe en clair correspond à un mot de passe haché.

    :param plain_password: Mot de passe en clair.
    :type plain_password: str
    :param hashed_password: Mot de passe haché stocké en base.
    :type hashed_password: str
    :return: `True` si le mot de passe correspond, `False` sinon.
    :rtype: bool
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Génère un jeton JWT pour l'authentification.

    :param data: Données à encoder dans le token (ex: email de l'utilisateur).
    :type data: dict
    :param expires_delta: Durée d'expiration du token (par défaut : durée définie dans les paramètres).
    :type expires_delta: Optional[timedelta]
    :return: Token JWT encodé.
    :rtype: str
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict:
    """
    Décode un token JWT pour extraire les informations de l'utilisateur.

    :param token: Jeton JWT encodé.
    :type token: str
    :return: Données extraites du token.
    :rtype: dict
    """
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


def current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """
    Dépendance FastAPI permettant de récupérer l'utilisateur authentifié à partir d'un token JWT.

    - Vérifie la validité du token.
    - Récupère l'utilisateur correspondant en base de données.

    :param token: Jeton d'accès récupéré via OAuth2PasswordBearer.
    :type token: str
    :param db: Session SQLAlchemy injectée pour récupérer l'utilisateur.
    :type db: Session
    :raises HTTPException:
        - 401 si le token est invalide ou si l'email est absent.
        - 404 si l'utilisateur correspondant au token n'existe pas.
    :return: L'utilisateur authentifié.
    :rtype: User
    """
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
