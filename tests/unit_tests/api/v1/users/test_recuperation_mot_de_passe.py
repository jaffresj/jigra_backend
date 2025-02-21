"""
Tests unitaires pour la récupération du mot de passe.
"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app

client = TestClient(app)


def test_recuperation_mot_de_passe_success(db_session: Session, fake_user, monkeypatch):
    """Test l'envoi d'un email de récupération."""

    monkeypatch.setattr(
        "app.api.v1.users.send_password_reset_email", lambda email, token, url: None
    )

    response = client.post(
        "/api/v1/users/recuperation_mot_de_passe",
        json={"mail": "test@example.com", "url": "https://example.com/reset-password"},
    )
    print(response.json())

    assert response.status_code == 200
    assert response.json()["message"] == "Password reset email sent"


def test_recuperation_mot_de_passe_invalid_email(db_session: Session):
    """Test avec un email inexistant."""
    response = client.post(
        "/api/v1/users/recuperation_mot_de_passe",
        json={"mail": "wrong@example.com"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Mail not found"
