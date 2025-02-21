"""
Tests unitaires pour le changement de mot de passe via token.
"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.utils.security import create_access_token

client = TestClient(app)


def test_changer_mot_de_passe_success(db_session: Session, fake_user):
    """Test le changement de mot de passe avec un token valide."""
    token = create_access_token({"sub": "test@example.com"})

    response = client.post(
        "/api/v1/users/changer_mot_de_passe",
        json={"token": token, "mot_de_passe": "newpassword"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Password successfully changed"


def test_changer_mot_de_passe_invalid_token(db_session: Session):
    """Test le changement de mot de passe avec un token invalide."""
    response = client.post(
        "/api/v1/users/changer_mot_de_passe",
        json={"token": "invalidtoken", "mot_de_passe": "newpassword"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid token"
