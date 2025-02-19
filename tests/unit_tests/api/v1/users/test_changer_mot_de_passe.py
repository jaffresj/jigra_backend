"""
Tests unitaires pour le changement de mot de passe via token.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.config import get_db
from app.models.user import User
from app.utils.security import hash_password, create_access_token
from sqlalchemy.orm import Session

client = TestClient(app)


@pytest.fixture
def test_user(db_session: Session):
    """Crée un utilisateur de test."""
    user = User(
        nom="Test",
        prenom="User",
        mail="test@example.com",
        mot_de_passe=hash_password("oldpassword"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_changer_mot_de_passe_success(db_session: Session, test_user):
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
