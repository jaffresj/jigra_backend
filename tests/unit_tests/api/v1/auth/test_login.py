from app.models.role import Role
from app.models.user import User
from app.models.user_role import UserRole
from app.utils.security import hash_password


def test_login_success(client, db_session):
    """
    Teste la connexion réussie d'un utilisateur.
    """
    # Créer un utilisateur dans la base de données
    password = hash_password("password123")
    user = User(
        prenom="John",
        nom="Doe",
        mail="john.doe@example.com",
        mot_de_passe=password,
    )

    db_session.add(user)
    db_session.flush()
    
    user_role = UserRole(user_fk=user.id, role_fk="chercheur")

    db_session.add(user_role)
    db_session.commit()

    response = client.post(
        "api/v1/auth/login", data={"username": "john.doe@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client, db_session):
    """
    Teste la connexion avec un mot de passe incorrect.
    """
    # Créer un utilisateur dans la base de données
    password = hash_password("password123")
    user = User(
        prenom="John",
        nom="Doe",
        mail="john.doe@example.com",
        mot_de_passe=password,
    )
    db_session.add(user)
    db_session.flush()
    
    user_role = UserRole(user_fk=user.id, role_fk="chercheur")

    db_session.add(user_role)
    db_session.commit()

    response = client.post(
        "api/v1/auth/login", data={"username": "john.doe@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_nonexistent_user(client, db_session):
    """
    Teste la connexion avec un email inexistant.
    """
    response = client.post(
        "api/v1/auth/login", data={"username": "nonexistent@example.com", "password": "password123"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"
