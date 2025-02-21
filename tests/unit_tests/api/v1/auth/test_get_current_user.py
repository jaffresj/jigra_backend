from datetime import timedelta

from app.models.user import User
from app.utils.security import create_access_token, hash_password


def test_get_current_user_success(client, db_session):
    """
    Teste la récupération réussie des informations de l'utilisateur authentifié.
    """
    # Créer un utilisateur dans la base de données
    password = hash_password("password123")
    user = User(prenom="John", nom="Doe", mail="john.doe@example.com", mot_de_passe=password)
    db_session.add(user)
    db_session.commit()

    # Créer un jeton d'accès pour l'utilisateur
    access_token = create_access_token(data={"sub": user.mail}, expires_delta=timedelta(minutes=30))

    response = client.get(
        "/api/v1/auth/me",  # Assurez-vous que le chemin est correct
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["mail"] == "john.doe@example.com"


def test_get_current_user_invalid_token(client, db_session):
    """
    Teste la récupération des informations de l'utilisateur avec un jeton invalide.
    """
    # Utiliser un jeton JWT mal formé mais avec la structure correcte
    invalid_token = (
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwia"
        "WF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    )

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {invalid_token}"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_get_current_user_nonexistent(client, db_session):
    """
    Teste la récupération des informations d'un utilisateur inexistant.
    """
    # Créer un jeton d'accès pour un utilisateur inexistant
    access_token = create_access_token(
        data={"sub": "nonexistent@example.com"}, expires_delta=timedelta(minutes=30)
    )

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
