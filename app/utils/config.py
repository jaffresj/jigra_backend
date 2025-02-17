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
    :ivar str APP_ENV: Environnement d'exécution (`development`, `production`, etc.).
    :ivar str HOST: Adresse IP ou nom d'hôte du serveur.
    :ivar int PORT: Port sur lequel l'application écoute.
    :ivar bool RELOAD: Indique si l'application doit se recharger automatiquement.
    """

    DATABASE_URL: str = os.getenv("DATABASE_URL") or "sqlite:///db.sqlite"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", 8000))
    RELOAD: bool = os.getenv("RELOAD", "True").lower() in ["true", "1"]


# Instance globale des paramètres
settings = Settings()
