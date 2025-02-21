# tests/unit_tests/api/v1/project/test_get_project_users.py

"""
Module de tests pour la récupération des utilisateurs associés à un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/users`, qui permet d'obtenir la liste des utilisateurs associés à un projet.

## Fonctionnalités testées :
- ✅ Récupération des utilisateurs pour un projet existant contenant des utilisateurs.
- ✅ Gestion du cas où un projet existe mais ne possède aucun utilisateur.
- ❌ Gestion du cas où le projet n'existe pas.

## Tests :
- `test_get_project_users_success_with_users` : Vérifie que l'endpoint retourne la liste des utilisateurs d'un projet.
- `test_get_project_users_success_without_users` : Vérifie que l'endpoint retourne une liste vide si le projet
    n'a pas d'utilisateurs.
- `test_get_project_users_not_found` : Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.
"""

import pytest

from app.models.project import Project
from app.models.user import User


@pytest.fixture
def project_with_users(db_session):
    """
    Crée un projet avec des utilisateurs associés.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Tuple contenant le projet créé et la liste des utilisateurs ajoutés.
    :rtype: tuple(Project, list)
    """
    # Créer le projet
    project = Project(nom="ProjetAvecUsers", description="Projet avec utilisateurs")
    db_session.add(project)
    db_session.commit()

    # Créer des utilisateurs
    user1 = User(prenom="Alice", nom="Dupont", mail="alice@example.com", mot_de_passe="hashed_pw1")
    user2 = User(prenom="Bob", nom="Martin", mail="bob@example.com", mot_de_passe="hashed_pw2")
    db_session.add_all([user1, user2])
    db_session.commit()

    # Associer les utilisateurs au projet via la relation "users"
    project.users.append(user1)
    project.users.append(user2)
    db_session.commit()

    return project, [user1, user2]


@pytest.fixture
def project_without_users(db_session):
    """
    Crée un projet sans utilisateurs associés.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetSansUsers", description="Projet sans utilisateurs")
    db_session.add(project)
    db_session.commit()
    return project


def test_get_project_users_success_with_users(client, db_session, project_with_users):
    """
    Vérifie la récupération des utilisateurs associés à un projet existant ayant des utilisateurs.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_users: Tuple contenant (projet, liste d'utilisateurs).
    :type project_with_users: tuple(Project, list)
    """
    project, expected_users = project_with_users
    response = client.get(f"/api/v1/projet/{project.nom}/users")
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    # Vérifie que le nombre d'utilisateurs renvoyé correspond
    assert len(data["users"]) == len(expected_users)
    # Vérifie qu'au moins chaque utilisateur a une adresse email
    for user in data["users"]:
        assert "mail" in user


def test_get_project_users_success_without_users(client, db_session, project_without_users):
    """
    Vérifie la récupération d'une liste vide pour un projet existant sans utilisateurs associés.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_without_users: Projet sans utilisateurs associés.
    :type project_without_users: Project
    """
    response = client.get(f"/api/v1/projet/{project_without_users.nom}/users")
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    assert data["users"] == []


def test_get_project_users_not_found(client):
    """
    Vérifie que la tentative de récupération des utilisateurs pour un projet inexistant renvoie une erreur.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.get("/api/v1/projet/ProjetInexistant/users")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
