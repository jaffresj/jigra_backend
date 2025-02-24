"""
Module de configuration des paramètres de l'application.

Ce module charge les variables d'environnement depuis un fichier `.env`
et expose les paramètres sous forme d'une classe `Settings` pour une gestion centralisée.
"""

import os

from dotenv import load_dotenv
from pydantic.v1 import BaseSettings

# Charger le fichier .env
load_dotenv()


class Settings(BaseSettings):
    """
    Classe contenant les paramètres de configuration de l'application.

    Les valeurs sont chargées depuis les variables d'environnement ou `.env`.

    :ivar str DATABASE_URL: URL de connexion à la base de données.
    :ivar str TEST_DATABASE_URL: URL de connexion à la base de données de test.
    :ivar str APP_ENV: Environnement d'exécution (`development`, `production`, etc.).
    :ivar str HOST: Adresse IP ou nom d'hôte du serveur.
    :ivar int PORT: Port sur lequel l'application écoute.
    :ivar bool RELOAD: Indique si l'application doit se recharger automatiquement.
    :ivar str SECRET_KEY: Secret key for logging.
    :ivar str ALGORITHM: Algorithm wich will used for logging.
    :ivar str ACCESS_TOKEN_EXPIRE_MINUTES: Number of minutes a token expire.
    """

    DATABASE_URL: str = os.getenv("DATABASE_URL") or "sqlite:///db.sqlite"
    TEST_DATABASE_URL: str = os.getenv("TEST_DATABASE_URL") or "sqlite:///test.sqlite"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", 8000))
    RELOAD: bool = os.getenv("RELOAD", "True").lower() in ["true", "1"]
    SECRET_KEY = os.getenv("SECRET_KEY", None)
    ALGORITHM = os.getenv("ALGORITHM", None)
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_EMAIL = os.getenv("SMTP_EMAIL", None)
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", None)
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")


# Instance globale des paramètres
settings = Settings()
