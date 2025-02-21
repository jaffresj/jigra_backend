# tests/unit_tests/api/v1/project/test_update_project_user_role.py

"""
Module de tests pour la mise à jour du rôle d'un utilisateur dans un projet.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/users/{id}/role`,
permettant de modifier le rôle d'un utilisateur déjà associé à un projet.

## Fonctionnalités testées :
- ✅ Mise à jour réussie du rôle d'un utilisateur.
- ✅ Gestion des erreurs lorsque le projet est introuvable.
- ✅ Gestion des erreurs lorsque l'utilisateur n'est pas associé au projet.
- ✅ Gestion des erreurs lorsque le rôle fourni est invalide.

## Tests :
- `test_update_project_user_role_success` : Vérifie que la mise à jour du rôle fonctionne correctement.
- `test_update_project_user_role_project_not_found` : Vérifie qu'une erreur est renvoyée lorsque le projet
    est inexistant.
- `test_update_project_user_role_user_not_found` : Vérifie qu'une erreur est renvoyée lorsqu'on tente de modifier
    le rôle d'un utilisateur qui n'est pas dans le projet.
- `test_update_project_user_role_invalid_role` : Vérifie qu'une erreur est renvoyée lorsqu'un rôle invalide est fourni.
"""

import pytest

from app.models.project import Project
from app.models.role import RoleEnum
from app.models.user import User


@pytest.fixture
def project_with_single_user(db_session):
    """
    Crée un projet avec un utilisateur unique.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Tuple contenant (projet, utilisateur associé).
    :rtype: tuple(Project, User)
    """
    project = Project(nom="ProjetRoleTest", description="Projet pour test de mise à jour de rôle")
    db_session.add(project)
    db_session.commit()

    user = User(
        prenom="Jean", nom="Dupont", mail="jean.dupont@example.com", mot_de_passe="hashed_pw"
    )
    db_session.add(user)
    db_session.commit()

    project.users.append(user)
    db_session.commit()

    return project, user


def test_update_project_user_role_success(client, db_session, project_with_single_user):
    """
    Vérifie que la mise à jour du rôle d'un utilisateur associé à un projet est réussie.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_single_user: Tuple contenant (projet, utilisateur associé).
    :type project_with_single_user: tuple(Project, User)
    """
    project, user = project_with_single_user
    new_role = "Chercheur"

    response = client.put(f"/api/v1/projet/{project.nom}/users/{user.id}/role?role={new_role}")

    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "User role updated"

    updated_user = db_session.query(User).filter(User.id == user.id).first()
    assert updated_user.role == new_role


def test_update_project_user_role_project_not_found(client):
    """
    Vérifie que la mise à jour du rôle d'un utilisateur dans un projet inexistant renvoie une erreur.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.put("/api/v1/projet/ProjetInexistant/users/1/role?role=Chercheur")

    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_update_project_user_role_user_not_found(client, db_session, project_with_single_user):
    """
    Vérifie qu'une erreur est retournée lorsqu'on tente de modifier le rôle
    d'un utilisateur qui n'est pas dans le projet.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_single_user: Tuple contenant (projet, utilisateur associé).
    :type project_with_single_user: tuple(Project, User)
    """
    project, _ = project_with_single_user

    new_user = User(
        prenom="Not", nom="Member", mail="not.member@example.com", mot_de_passe="hashed_pw"
    )
    db_session.add(new_user)
    db_session.commit()

    response = client.put(f"/api/v1/projet/{project.nom}/users/{new_user.id}/role?role=Chercheur")

    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find user"


def test_update_project_user_role_invalid_role(client, db_session, project_with_single_user):
    """
    Vérifie qu'une erreur est retournée lorsqu'un rôle invalide est fourni.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_single_user: Tuple contenant (projet, utilisateur associé).
    :type project_with_single_user: tuple(Project, User)
    """
    project, user = project_with_single_user
    invalid_role = "InvalideRole"

    response = client.put(f"/api/v1/projet/{project.nom}/users/{user.id}/role?role={invalid_role}")

    assert response.status_code == 400
    expected_detail = f"Invalid role. Choose one of: {[r.value for r in RoleEnum]}"
    assert response.json()["detail"] == expected_detail
