# tests/unit_tests/api/v1/project/test_add_project_user.py

"""
Module de tests pour l'ajout d'un utilisateur à un projet.

Ce module contient des tests unitaires permettant de vérifier que l'ajout d'un utilisateur
à un projet fonctionne correctement en respectant les règles de gestion.

## Fonctionnalités testées :
- ✅ Un administrateur peut ajouter un utilisateur au projet.
- ❌ Un administrateur ne peut pas ajouter un utilisateur à un projet inexistant.
- ❌ Un administrateur ne peut pas ajouter un utilisateur qui n'existe pas.
- ❌ Un administrateur ne peut pas ajouter un utilisateur déjà présent dans le projet.

## Fixtures :
- `project_with_admin` : Crée un projet avec un administrateur.
- `new_user` : Crée un utilisateur qui n'est pas encore membre d'un projet.
- `authenticated_client` : Crée un client authentifié (administrateur d'un projet).

## Tests :
- `test_add_project_user_success` : Vérifie l'ajout correct d'un utilisateur au projet.
- `test_add_project_user_project_not_found` : Vérifie qu'on ne peut pas ajouter un utilisateur à un projet inexistant.
- `test_add_project_user_user_not_found` : Vérifie qu'on ne peut pas ajouter un utilisateur qui n'existe pas.
- `test_add_project_user_already_in_project` : Vérifie qu'on ne peut pas ajouter un utilisateur déjà membre du projet.
"""

import pytest
from starlette.testclient import TestClient

from app.models import RoleEnum
from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.user import User
from app.models.user_role import UserRole
from app.utils.security import create_access_token, hash_password


@pytest.fixture
def project_with_admin(db_session):
    """
    Crée un projet et associe un administrateur.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Projet créé avec un administrateur.
    :rtype: Project
    """
    project = Project(nom="ProjetAvecAdmin", description="Projet avec un administrateur")
    db_session.add(project)
    db_session.commit()

    # Ajouter l'utilisateur authentifié comme administrateur du projet
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    return project


@pytest.fixture
def new_user(db_session):
    """
    Crée un nouvel utilisateur sans projet associé.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Utilisateur créé.
    :rtype: User
    """
    user = User(
        prenom="New", nom="User", mail="new.user@example.com", mot_de_passe="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def authenticated_client(client: TestClient, db_session):
    """
    Crée un client authentifié représentant un administrateur d'un projet.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Client de test avec un administrateur authentifié.
    :rtype: TestClient
    """
    admin_user = User(
        prenom="Admin", nom="User", mail="admin@example.com", mot_de_passe=hash_password("password")
    )
    db_session.add(admin_user)
    db_session.commit()

    user_role = UserRole(role_fk=RoleEnum.CHERCHEUR, user_fk=admin_user.id)
    db_session.add(user_role)
    db_session.commit()

    token = create_access_token(data={"sub": admin_user.mail})
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


def test_add_project_user_success(authenticated_client, db_session, project_with_admin, new_user):
    """
    Vérifie qu'un administrateur peut ajouter un utilisateur au projet.

    :param authenticated_client: Client authentifié représentant un administrateur.
    :type authenticated_client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Projet existant avec un administrateur.
    :type project_with_admin: Project
    :param new_user: Utilisateur à ajouter.
    :type new_user: User
    """
    project = project_with_admin
    user = new_user

    response = authenticated_client.post(f"/api/v1/projet/{project.nom}/users/{user.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "User added"

    refreshed_project = db_session.query(Project).filter(Project.nom == project.nom).first()
    assert user in refreshed_project.users


def test_add_project_user_project_not_found(authenticated_client):
    """
    Vérifie qu'on ne peut pas ajouter un utilisateur à un projet inexistant.

    :param authenticated_client: Client authentifié représentant un administrateur.
    :type authenticated_client: TestClient
    """
    response = authenticated_client.post("/api/v1/projet/ProjetInexistant/users/1")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_add_project_user_user_not_found(authenticated_client, db_session, project_with_admin):
    """
    Vérifie qu'on ne peut pas ajouter un utilisateur qui n'existe pas à un projet.

    :param authenticated_client: Client authentifié représentant un administrateur.
    :type authenticated_client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Projet existant avec un administrateur.
    :type project_with_admin: Project
    """
    project = project_with_admin
    response = authenticated_client.post(f"/api/v1/projet/{project.nom}/users/999")
    assert response.status_code == 400
    assert response.json()["detail"] == "User not found"


def test_add_project_user_already_in_project(
    authenticated_client, db_session, project_with_admin, new_user
):
    """
    Vérifie qu'on ne peut pas ajouter un utilisateur déjà membre du projet.

    :param authenticated_client: Client authentifié représentant un administrateur.
    :type authenticated_client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Projet existant avec un administrateur.
    :type project_with_admin: Project
    :param new_user: Utilisateur déjà ajouté au projet.
    :type new_user: User
    """
    project = project_with_admin
    user = new_user

    project.users.append(user)
    db_session.commit()

    response = authenticated_client.post(f"/api/v1/projet/{project.nom}/users/{user.id}")
    assert response.status_code == 400
    assert response.json()["detail"] == "User already in the project"
