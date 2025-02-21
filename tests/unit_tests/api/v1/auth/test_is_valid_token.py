from datetime import timedelta

from fastapi.testclient import TestClient

from app.main import app
from app.utils.security import create_access_token

client = TestClient(app)


def test_is_valid_token_success():
    """
    Teste la validité d'un jeton JWT valide.
    """
    access_token = create_access_token(
        data={"sub": "test@example.com"}, expires_delta=timedelta(minutes=30)
    )

    response = client.get(f"/api/v1/auth/is_valid_token?token={access_token}")
    assert response.status_code == 200
    assert response.json() is True


def test_is_valid_token_expired():
    """
    Teste un jeton expiré qui devrait être invalide.
    """
    expired_token = create_access_token(
        data={"sub": "test@example.com"},
        expires_delta=timedelta(seconds=-1),  # Expiré immédiatement
    )

    response = client.get(f"/api/v1/auth/is_valid_token?token={expired_token}")
    assert response.status_code == 200
    assert response.json() is False


def test_is_valid_token_invalid():
    """
    Teste un jeton JWT invalide.
    """
    invalid_token = (
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwiaWF0IjoxNTE2MjM5MDIyfQ"
        ".fakeSignature"
    )

    response = client.get(f"/api/v1/auth/is_valid_token?token={invalid_token}")
    assert response.status_code == 200
    assert response.json() is False


def test_is_valid_token_missing():
    """
    Teste la requête sans fournir de jeton.
    """
    response = client.get("/api/v1/auth/is_valid_token")
    assert response.status_code == 422  # Unprocessable Entity, car `token` est requis
