"""
Module de tests pour la suppression d'un administrateur de son propre rôle dans un projet.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/users/me/remove_admin`,
permettant à un administrateur de renoncer à son rôle d'administrateur dans un projet.

## Fonctionnalités testées :
- ✅ Suppression réussie du rôle d'administrateur.
- ✅ Gestion des erreurs lorsque le projet est introuvable.
- ✅ Gestion des erreurs lorsque l'utilisateur n'est pas administrateur.
- ✅ Gestion des erreurs lorsque l'utilisateur est le dernier administrateur du projet.

## Tests :
- `test_remove_self_as_admin_success` : Vérifie qu'un administrateur peut se retirer s'il reste
 au moins un autre administrateur.
- `test_remove_self_as_admin_project_not_found` : Vérifie qu'une erreur est renvoyée lorsque le projet n'existe pas.
- `test_remove_self_as_admin_not_admin` : Vérifie qu'une erreur est renvoyée lorsque l'utilisateur
 n'est pas administrateur.
- `test_remove_self_as_admin_last_admin` : Vérifie qu'un administrateur ne peut pas se retirer s'il est le dernier.
"""

import pytest
from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.user import User
from app.utils.security import current_user


@pytest.fixture
def project_with_admin(db_session, fake_user):
    """
    Crée un projet avec un administrateur unique.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param fake_user: Utilisateur de test servant d'administrateur.
    :type fake_user: User
    :return: Tuple contenant (projet, administrateur associé).
    :rtype: tuple(Project, User)
    """
    project = Project(nom="ProjetAdminTest", description="Projet avec un seul admin")
    db_session.add(project)
    db_session.commit()

    admin = fake_user
    project.users.append(admin)
    db_session.commit()

    project_admin = ProjectAdmin(project_fk=project.id, user_fk=admin.id)
    db_session.add(project_admin)
    db_session.commit()

    return project, admin


def test_remove_self_as_admin_success(client, db_session, project_with_admin, fake_user):
    """
    Vérifie qu'un administrateur peut se retirer si un autre administrateur est présent.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Tuple contenant (projet, administrateur associé).
    :type project_with_admin: tuple(Project, User)
    :param fake_user: Utilisateur administrateur de test.
    :type fake_user: User
    """
    project, admin = project_with_admin

    # Ajouter un deuxième administrateur
    second_admin = User(
        prenom="Second", nom="Admin", mail="second.admin@example.com", mot_de_passe="hashed_pw"
    )
    db_session.add(second_admin)
    db_session.commit()

    project.users.append(second_admin)
    db_session.commit()

    new_admin = ProjectAdmin(project_fk=project.id, user_fk=second_admin.id)
    db_session.add(new_admin)
    db_session.commit()

    # Supprimer le rôle d'admin du premier utilisateur
    response = client.put(f"/api/v1/projet/{project.nom}/users/me/remove_admin")

    assert response.status_code == 200
    assert response.json()["detail"] == "Vous n'êtes plus administrateur de ce projet."

    # Vérifier que l'utilisateur n'est plus administrateur
    admin_still_exists = (
        db_session.query(ProjectAdmin).filter_by(project_fk=project.id, user_fk=admin.id).first()
    )
    assert admin_still_exists is None


def test_remove_self_as_admin_project_not_found(client):
    """
    Vérifie qu'une erreur est retournée lorsqu'on tente de retirer son rôle d'admin
    dans un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.put("/api/v1/projet/ProjetInexistant/users/me/remove_admin")

    assert response.status_code == 404
    assert response.json()["detail"] == "Le projet spécifié est introuvable."


def test_remove_self_as_admin_not_admin(client, db_session, project_with_admin, fake_user):
    """
    Vérifie qu'une erreur est retournée lorsqu'un utilisateur non-administrateur
    tente de se retirer du rôle d'administrateur.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Tuple contenant (projet, administrateur associé).
    :type project_with_admin: tuple(Project, User)
    :param fake_user: Utilisateur non-administrateur de test.
    :type fake_user: User
    """
    project, _ = project_with_admin

    # Créer un utilisateur qui n'est pas administrateur
    non_admin_user = User(
        prenom="Not", nom="Admin", mail="not.admin@example.com", mot_de_passe="hashed_pw"
    )
    db_session.add(non_admin_user)
    db_session.commit()

    project.users.append(non_admin_user)
    db_session.commit()

    client.app.dependency_overrides[current_user] = lambda: non_admin_user

    # Essayer de retirer son rôle d'administrateur (alors qu'il ne l'est pas)
    response = client.put(f"/api/v1/projet/{project.nom}/users/me/remove_admin")

    assert response.status_code == 403
    assert (
        response.json()["detail"] == "Vous devez être administrateur pour effectuer cette action."
    )


def test_remove_self_as_admin_last_admin(client, db_session, project_with_admin):
    """
    Vérifie qu'un administrateur ne peut pas se retirer s'il est le dernier.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_admin: Tuple contenant (projet, administrateur associé).
    :type project_with_admin: tuple(Project, User)
    """
    project, admin = project_with_admin

    response = client.put(f"/api/v1/projet/{project.nom}/users/me/remove_admin")

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Impossible de vous retirer en tant qu'administrateur,"
        " car vous êtes le dernier administrateur du projet."
    )
