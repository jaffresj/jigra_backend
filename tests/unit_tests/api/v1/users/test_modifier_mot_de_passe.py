from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.utils.security import create_access_token, verify_password

client = TestClient(app)


def test_change_password_success(db_session: Session, fake_user):
    """
    Teste la modification du mot de passe lorsque tous les paramètres sont corrects.
    """
    # Création d'un token avec le payload contenant l'id de l'utilisateur
    token = create_access_token({"sub": str(fake_user.id)})
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "oldpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Password successfully changed"

    # Vérifie que le mot de passe a bien été modifié dans la BDD
    db_session.refresh(fake_user)
    assert verify_password("newpassword", fake_user.mot_de_passe)


def test_change_password_invalid_token(db_session: Session, fake_user):
    """
    Teste le cas où le token est invalide (décodage échoue).
    """
    invalid_token = "token_invalide"
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "oldpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {invalid_token}"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid token"


def test_change_password_user_not_found(db_session: Session):
    """
    Teste le cas où le token est valide mais l'utilisateur n'existe pas.
    """
    # On crée un token avec un id inexistant (par exemple "99999")
    token = create_access_token({"sub": "99999"})
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "oldpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_change_password_incorrect_old_password(db_session: Session, fake_user):
    """
    Teste le cas où l'ancien mot de passe fourni est incorrect.
    """
    token = create_access_token({"sub": str(fake_user.id)})
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "wrongpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Incorrect password"
