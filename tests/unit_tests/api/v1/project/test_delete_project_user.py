# tests/unit_tests/api/v1/project/test_delete_project_user.py

"""
Module de tests pour la suppression d'un utilisateur d'un projet.

Ce module contient des tests unitaires permettant de vérifier que la suppression d'un utilisateur
d'un projet fonctionne correctement via l'endpoint DELETE /api/v1/projet/{nom}/users/{id}.
Cet endpoint utilise la dépendance `current_user` pour vérifier que l'utilisateur authentifié
est administrateur du projet.

## Fonctionnalités testées :
- ✅ Suppression réussie d'un utilisateur d'un projet existant lorsque l'utilisateur courant est administrateur.
- ❌ Tentative de suppression d'un utilisateur pour un projet inexistant.
- ❌ Tentative de suppression d'un utilisateur inexistant dans un projet existant.

## Fixtures :
- `project_with_user` : Crée un projet et y associe un utilisateur.
- `project_without_users` : Crée un projet sans utilisateurs associés.

## Tests :
- `test_delete_project_user_success` : Vérifie qu'un utilisateur peut être supprimé avec succès.
- `test_delete_project_user_project_not_found` : Vérifie que la suppression échoue si le projet est inexistant.
- `test_delete_project_user_not_found` : Vérifie que la suppression échoue si l'utilisateur n'est pas associé au projet.
"""

import pytest

from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.user import User


@pytest.fixture
def project_with_user(db_session):
    """
    Crée un projet et y associe un utilisateur.

    :param db_session: Session SQLAlchemy de test.
    :return: Tuple contenant le projet créé et l'utilisateur associé.
    :rtype: tuple(Project, User)
    """
    # Créer le projet
    project = Project(
        nom="ProjetDeleteUser", description="Projet pour test de suppression d'utilisateur"
    )
    db_session.add(project)
    db_session.commit()

    # Créer un utilisateur à associer
    user = User(
        prenom="Test", nom="User", mail="test.user@example.com", mot_de_passe="hashed_password"
    )
    db_session.add(user)
    db_session.commit()

    # Associer l'utilisateur au projet
    project.users.append(user)
    db_session.commit()

    return project, user


@pytest.fixture
def project_without_users(db_session):
    """
    Crée un projet sans utilisateurs associés.

    :param db_session: Session SQLAlchemy de test.
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetSansUser", description="Projet sans utilisateur associé")
    db_session.add(project)
    db_session.commit()
    return project


def test_delete_project_user_success(client, db_session, project_with_user):
    """
    Teste la suppression réussie d'un utilisateur associé à un projet.

    Vérifie que, lorsque l'utilisateur courant (fournit par `current_user` et ayant id=1)
    est administrateur du projet, la suppression d'un membre fonctionne correctement.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy de test.
    :param project_with_user: Tuple contenant (projet, utilisateur associé).
    """
    project, user = project_with_user

    # Ajouter le dummy admin (id=1) comme administrateur du projet
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    response = client.delete(f"/api/v1/projet/{project.nom}/users/{user.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "User removed"

    refreshed_project = db_session.query(Project).filter(Project.nom == project.nom).first()
    assert user not in refreshed_project.users


def test_delete_project_user_project_not_found(client):
    """
    Teste la suppression d'un utilisateur pour un projet inexistant.

    :param client: Instance du client de test FastAPI.
    """
    response = client.delete("/api/v1/projet/ProjetInexistant/users/1")
    # Selon l'implémentation, l'API renvoie 400 si le projet n'est pas trouvé.
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_delete_project_user_not_found(client, db_session, project_without_users):
    """
    Teste la suppression d'un utilisateur inexistant dans un projet existant.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy de test.
    :param project_without_users: Projet sans utilisateurs associés.
    """
    project = project_without_users

    # Ajouter le dummy admin (id=1) comme administrateur du projet
    admin_assoc = ProjectAdmin(project_fk=project.id, user_fk=1)
    db_session.add(admin_assoc)
    db_session.commit()

    response = client.delete(f"/api/v1/projet/{project.nom}/users/999")
    assert response.status_code == 400
    assert response.json()["detail"] == "User not found in project"
