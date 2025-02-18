"""
Tests unitaires pour l'endpoint /auth/signup.
"""

from app.models.user import User


def test_signup_success(client, db_session):
    """
    Teste l'inscription d'un nouvel utilisateur avec succès.
    """
    response = client.post(
        "api/v1/auth/signup",
        json={
            "prenom": "John",
            "nom": "Doe",
            "mail": "john.doe@example.com",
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
    db_session.commit()

    response = client.post(
        "api/v1/auth/signup",
        json={
            "prenom": "John",
            "nom": "Doe",
            "mail": "jane.doe@example.com",
            "mot_de_passe": "password123",
        },
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Email already taken"
