# tests/unit_tests/api/v1/project/test_promote_user.py

"""
Module de tests pour la promotion d'un utilisateur en administrateur de projet.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/users/{id}/make_admin`,
qui permet à un administrateur de projet de promouvoir un autre membre.

## Fonctionnalités testées :
- ✅ Promotion réussie d'un membre en administrateur.
- ✅ Vérification que seul un administrateur peut promouvoir un utilisateur.
- ✅ Empêchement de la promotion d'un utilisateur non membre du projet.
- ✅ Empêchement de la promotion d'un utilisateur déjà administrateur.
- ✅ Gestion du cas où le projet n'existe pas.

## Tests :
- `test_promote_user_success` : Vérifie qu'un administrateur peut promouvoir un utilisateur membre du projet.
- `test_promote_user_not_admin` : Vérifie qu'un utilisateur non administrateur ne peut pas
 promouvoir d'autres utilisateurs.
- `test_promote_user_not_member` : Vérifie qu'on ne peut pas promouvoir un utilisateur qui n'est pas membre du projet.
- `test_promote_user_already_admin` : Vérifie qu'on ne peut pas promouvoir un utilisateur qui est déjà administrateur.
- `test_promote_user_project_not_found` : Vérifie que l'endpoint renvoie une erreur si le projet n'existe pas.
"""

from datetime import date, timedelta

import pytest

from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.user import User


@pytest.fixture
def project_setup(db_session):
    """
    Crée un projet de test.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Projet créé.
    :rtype: Project
    """
    project = Project(
        nom="Projet Test",
        description="Un projet de test",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=False,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    return project


@pytest.fixture
def member_user(db_session):
    """
    Crée un utilisateur membre du projet.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Utilisateur créé.
    :rtype: User
    """
    member = User(
        id=2, nom="Member", prenom="User", mail="member@example.com", mot_de_passe="hashed"
    )
    db_session.add(member)
    db_session.commit()
    return member


def test_promote_user_success(client, db_session, project_setup, member_user):
    """
    Vérifie qu'un administrateur peut promouvoir un utilisateur en administrateur.

    Conditions :
    - Le créateur (id=1) est administrateur du projet.
    - L'utilisateur à promouvoir (id=2) est membre du projet.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_setup: Projet de test.
    :type project_setup: Project
    :param member_user: Utilisateur membre à promouvoir.
    :type member_user: User
    """
    project = project_setup

    # Ajouter current_user (id=1) comme admin
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    # Ajouter le membre au projet
    project.users.append(member_user)
    db_session.commit()

    response = client.put(f"/api/v1/projet/{project.nom}/users/{member_user.id}/make_admin")
    assert response.status_code == 200
    assert response.json()["detail"] == "User promoted to admin"

    # Vérifier en base que l'utilisateur est maintenant admin
    new_admin = (
        db_session.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == member_user.id)
        .first()
    )
    assert new_admin is not None


def test_promote_user_not_admin(client, db_session, project_setup, member_user):
    """
    Vérifie qu'un utilisateur non administrateur ne peut pas promouvoir d'autres utilisateurs.

    Le current_user (id=1) n'est PAS admin et la requête doit renvoyer une erreur 403.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_setup: Projet de test.
    :type project_setup: Project
    :param member_user: Utilisateur membre à promouvoir.
    :type member_user: User
    """
    project = project_setup

    # Ajouter le membre au projet
    project.users.append(member_user)
    db_session.commit()

    response = client.put(f"/api/v1/projet/{project.nom}/users/{member_user.id}/make_admin")
    assert response.status_code == 403
    assert response.json()["detail"] == "Only project admins can promote users"


def test_promote_user_not_member(client, db_session, project_setup, member_user):
    """
    Vérifie qu'on ne peut pas promouvoir un utilisateur qui n'est pas membre du projet.

    La requête doit renvoyer une erreur 400 avec "User not in project".

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_setup: Projet de test.
    :type project_setup: Project
    :param member_user: Utilisateur à promouvoir qui n'est pas membre.
    :type member_user: User
    """
    project = project_setup

    # Ajouter current_user comme admin
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    response = client.put(f"/api/v1/projet/{project.nom}/users/{member_user.id}/make_admin")
    assert response.status_code == 400
    assert response.json()["detail"] == "User not in project"


def test_promote_user_already_admin(client, db_session, project_setup, member_user):
    """
    Vérifie qu'on ne peut pas promouvoir un utilisateur qui est déjà administrateur.

    La requête doit renvoyer une erreur 400 avec "User is already an admin".

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_setup: Projet de test.
    :type project_setup: Project
    :param member_user: Utilisateur déjà administrateur.
    :type member_user: User
    """
    project = project_setup

    # Ajouter current_user comme admin
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    # Ajouter le membre au projet
    project.users.append(member_user)
    db_session.commit()

    # Ajouter déjà le membre en tant qu'admin
    existing_admin = ProjectAdmin(project_fk=project.id, user_fk=member_user.id)
    db_session.add(existing_admin)
    db_session.commit()

    response = client.put(f"/api/v1/projet/{project.nom}/users/{member_user.id}/make_admin")
    assert response.status_code == 400
    assert response.json()["detail"] == "User is already an admin"


def test_promote_user_project_not_found(client, db_session, member_user):
    """
    Vérifie que l'endpoint renvoie une erreur si le projet n'existe pas.

    La requête doit renvoyer une erreur 400 avec "Can't find this project".

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param member_user: Utilisateur à promouvoir.
    :type member_user: User
    """
    response = client.put(f"/api/v1/projet/NonExistentProject/users/{member_user.id}/make_admin")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
