"""
Tests unitaires pour le module de configuration des paramètres de l'application.

Ces tests vérifient que les variables d'environnement sont bien chargées
et que les valeurs par défaut fonctionnent correctement.
"""

import pytest

from app.utils.config import Settings


@pytest.fixture(scope="function")
def mock_env(monkeypatch):
    """
    Fixture pour simuler les variables d'environnement.

    :param monkeypatch: Utilisé pour modifier temporairement les variables d'environnement.
    :type monkeypatch: _pytest.monkeypatch.MonkeyPatch
    """
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./db_t.sqlite")
    monkeypatch.setenv("TEST_DATABASE_URL", "sqlite:///./test.sqlite")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("HOST", "localhost")
    monkeypatch.setenv("PORT", "5000")
    monkeypatch.setenv("RELOAD", "False")
    monkeypatch.setenv("SECRET_KEY", "test_secret")
    monkeypatch.setenv("ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    monkeypatch.setenv("SMTP_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_EMAIL", "user@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "password")
    monkeypatch.setenv("UPLOAD_DIR", "uploads")


def test_load_env(mock_env):
    """
    Vérifie que les variables d'environnement sont bien chargées.

    :raises: AssertionError si les valeurs ne correspondent pas aux attentes.
    """
    settings = Settings()  # Recréer une instance après le patching des variables

    assert settings.DATABASE_URL == "sqlite:///./db_t.sqlite", "DATABASE_URL mal chargé"
    assert settings.TEST_DATABASE_URL == "sqlite:///./test.sqlite", "TEST_DATABASE_URL mal chargé"
    assert settings.APP_ENV == "test", "APP_ENV mal chargé"
    assert settings.HOST == "localhost", "HOST mal chargé"
    assert settings.PORT == 5000, "PORT mal chargé"
    assert settings.RELOAD is False, "RELOAD mal chargé"
    assert settings.SECRET_KEY == "test_secret", "SECRET_KEY mal chargé"
    assert settings.ALGORITHM == "HS256", "ALGORITHM mal chargé"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 60, "ACCESS_TOKEN_EXPIRE_MINUTES mal chargé"
    assert settings.SMTP_SERVER == "smtp.gmail.com", "SMTP_SERVER mal chargé"
    assert settings.SMTP_PORT == 587, "SMTP_PORT mal chargé"
    assert settings.SMTP_EMAIL == "user@example.com", "SMTP_EMAIL mal chargé"
    assert settings.SMTP_PASSWORD == "password", "SMTP_PASSWORD mal chargé"
    assert settings.UPLOAD_DIR == "uploads", "UPLOAD_DIR mal chargé"
