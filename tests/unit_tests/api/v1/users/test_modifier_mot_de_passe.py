import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.utils.security import hash_password, create_access_token, verify_password
from sqlalchemy.orm import Session

client = TestClient(app)

@pytest.fixture
def test_user(db_session: Session):
    """
    Crée un utilisateur de test avec un mot de passe "oldpassword".
    On s'assure ici que l'id de l'utilisateur est utilisé dans le token.
    """
    user = User(
        prenom="Test",
        nom="User",
        mail="test@example.com",
        mot_de_passe=hash_password("oldpassword")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

def test_change_password_success(db_session: Session, test_user):
    """
    Teste la modification du mot de passe lorsque tous les paramètres sont corrects.
    """
    # Création d'un token avec le payload contenant l'id de l'utilisateur
    token = create_access_token({"sub": str(test_user.id)})
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "oldpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Password successfully changed"
    
    # Vérifie que le mot de passe a bien été modifié dans la BDD
    db_session.refresh(test_user)
    assert verify_password("newpassword", test_user.mot_de_passe)

def test_change_password_invalid_token(db_session: Session, test_user):
    """
    Teste le cas où le token est invalide (décodage échoue).
    """
    invalid_token = "token_invalide"
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "oldpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {invalid_token}"}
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
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_change_password_incorrect_old_password(db_session: Session, test_user):
    """
    Teste le cas où l'ancien mot de passe fourni est incorrect.
    """
    token = create_access_token({"sub": str(test_user.id)})
    response = client.post(
        "/api/v1/users/modifier_mot_de_passe",
        json={"old_password": "wrongpassword", "new_password": "newpassword"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Incorrect password"
