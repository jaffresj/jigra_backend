"""
Tests unitaires pour le module de configuration des paramètres de l'application.

Ces tests vérifient que les variables d'environnement sont bien chargées
et que les valeurs par défaut fonctionnent correctement.
"""

import os

import pytest

from app.utils.config import Settings


@pytest.fixture(scope="function")
def mock_env(monkeypatch):
    """
    Fixture pour simuler les variables d'environnement.

    :param monkeypatch: Utilisé pour modifier temporairement les variables d'environnement.
    :type monkeypatch: _pytest.monkeypatch.MonkeyPatch
    """
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.sqlite")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("HOST", "localhost")
    monkeypatch.setenv("PORT", "5000")
    monkeypatch.setenv("RELOAD", "False")


def test_load_env(mock_env):
    """
    Vérifie que les variables d'environnement sont bien chargées.

    :raises: AssertionError si les valeurs ne correspondent pas aux attentes.
    """
    settings = Settings()  # Recréer une instance après le patching des variables
    assert settings.DATABASE_URL == "sqlite:///./test.sqlite", "DATABASE_URL mal chargé"
    assert settings.APP_ENV == "test", "APP_ENV mal chargé"
    assert settings.HOST == "localhost", "HOST mal chargé"
    assert settings.PORT == 5000, "PORT mal chargé"
    assert settings.RELOAD is False, "RELOAD mal chargé"


def test_default_values():
    """
    Vérifie que les valeurs par défaut sont correctement appliquées
    si les variables d'environnement ne sont pas définies.

    :raises: AssertionError si les valeurs par défaut sont incorrectes.
    """
    os.environ.pop("DATABASE_URL", None)
    os.environ.pop("APP_ENV", None)
    os.environ.pop("HOST", None)
    os.environ.pop("PORT", None)
    os.environ.pop("RELOAD", None)

    settings = Settings()  # Recharger une instance après suppression des variables

    assert settings.DATABASE_URL is not None, "DATABASE_URL ne devrait pas être None"
    assert settings.APP_ENV == "development", "APP_ENV devrait être 'development' par défaut"
    assert settings.HOST == "127.0.0.1", "HOST devrait être '127.0.0.1' par défaut"
    assert settings.PORT == 8000, "PORT devrait être 8000 par défaut"
    assert settings.RELOAD is True, "RELOAD devrait être True par défaut"
