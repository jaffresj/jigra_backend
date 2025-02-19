"""
Tests unitaires pour la récupération du mot de passe.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.config import get_db
from app.models.user import User
from app.utils.security import create_access_token
from sqlalchemy.orm import Session

client = TestClient(app)


@pytest.fixture
def test_user(db_session: Session):
    """Crée un utilisateur de test."""
    user = User(
        nom="Test",
        prenom="User",
        mail="test@example.com",
        mot_de_passe="hashedpassword",  # Pour ce test, le contenu n'est pas vérifié
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_recuperation_mot_de_passe_success(db_session: Session, test_user, monkeypatch):
    """Test l'envoi d'un email de récupération."""
    # Remplace la fonction d'envoi d'email par une version factice qui ne fait rien
    monkeypatch.setattr("app.utils.email_service.send_password_reset_email", lambda email, token: None)

    response = client.post(
        "/api/v1/users/recuperation_mot_de_passe",
        json={"mail": "test@example.com"},
    )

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
