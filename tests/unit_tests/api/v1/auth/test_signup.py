"""
Tests unitaires pour l'endpoint /auth/signup.
"""

from app.models import RoleEnum
from app.models.user import User
from app.models.user_role import UserRole


def test_signup_success(client, db_session):
    """
    Teste l'inscription d'un nouvel utilisateur avec succès.
    """
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "prenom": "John",
            "nom": "Doe",
            "mail": "john.doe@example.com",
            "role": RoleEnum.CHERCHEUR,
            "mot_de_passe": "password123",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["mail"] == "john.doe@example.com"
    assert "id" in data


def test_signup_email_already_taken(client, db_session):
    """
    Teste l'inscription avec un email déjà utilisé.
    """

    existing_user = User(
        prenom="Jane",
        nom="Doe",
        mail="jane.doe@example.com",
        mot_de_passe="password123",
    )

    db_session.add(existing_user)
    db_session.flush()

    user_role = UserRole(user_fk=existing_user.id, role_fk="chercheur")

    db_session.add(user_role)
    db_session.commit()

    response = client.post(
        "api/v1/auth/signup",
        json={
            "prenom": "John",
            "nom": "Doe",
            "mail": "jane.doe@example.com",
            "role": "chercheur",
            "mot_de_passe": "password123",
        },
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Email already taken"


def test_signup_role_not_exists(client, db_session):
    """
    Teste l'inscription avec un rôle inexistant.
    """
    response = client.post(
        "api/v1/auth/signup",
        json={
            "prenom": "John",
            "nom": "Doe",
            "mail": "jane.doe@example.com",
            "role": "pdf",
            "mot_de_passe": "password123",
        },
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Role not found"
