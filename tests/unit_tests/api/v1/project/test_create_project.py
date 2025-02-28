# tests/unit_tests/api/v1/project/test_create_project.py

"""
Module de tests pour la création de projets.

Ce module contient des tests unitaires permettant de vérifier que la création d'un projet
fonctionne correctement via les endpoints FastAPI.

## Fonctionnalités testées :
- ✅ Création réussie d'un projet avec des données valides.
- ❌ Tentative de création avec un état inexistant.
- ❌ Tentative de création sans tous les champs obligatoires.
- ❌ Tentative de création avec un nom déjà existant.
- ❌ Tentative de création avec des dates invalides.
- ✅ Vérification que les utilisateurs spécifiés dans la requête sont bien ajoutés au projet.
- ✅ Vérification que l'utilisateur créateur du projet est automatiquement ajouté.

## Fixtures :
- `override_current_user` : Surcharge la dépendance `current_user` pour simuler un utilisateur authentifié.
- `users_in_db` : Crée des utilisateurs de test qui peuvent être ajoutés à un projet.
- `project_data` : Fournit des données valides pour la création d'un projet.

## Tests :
- `test_create_project_success` : Vérifie qu'un projet est correctement créé avec des utilisateurs associés.
- `test_create_project_invalid_state` : Vérifie qu'un projet ne peut pas être créé avec un état inexistant.
- `test_create_project_missing_fields` : Vérifie qu'un projet sans tous les champs obligatoires ne peut pas être créé.
- `test_create_project_duplicate_name` : Vérifie qu'un projet avec un nom déjà existant ne peut pas être créé.
- `test_create_project_invalid_dates` : Vérifie qu'un projet avec des dates invalides ne peut pas être créé.
- `test_create_project_users_added` : Vérifie que les utilisateurs fournis dans la requête sont bien ajoutés au projet.
- `test_create_project_creator_is_member` : Vérifie que l'utilisateur créateur du projet est bien membre du projet
 après sa création.
"""


from datetime import date, timedelta
from typing import List

import pytest

from app.models import User
from app.models.project import Project
from app.models.project_state import ProjectStateEnum


@pytest.fixture
def users_in_db(db_session) -> List[User]:
    """
    Crée plusieurs utilisateurs pour les tests et les ajoute à la base de données.

    :param db_session: Session SQLAlchemy de test.
    :return: Liste d'utilisateurs créés.
    """
    users = [
        User(nom="Alice", prenom="Doe", mail="alice@example.com", mot_de_passe="hashedpassword"),
        User(nom="Bob", prenom="Smith", mail="bob@example.com", mot_de_passe="hashedpassword"),
    ]
    db_session.add_all(users)
    db_session.commit()
    return users


@pytest.fixture
def project_data(users_in_db):
    """
    Fournit des données valides pour la création d'un projet.

    :return: Dictionnaire contenant les données du projet.
    :rtype: dict
    """
    return {
        "nom": "Projet Test",
        "description": "Un projet de test",
        "debut": date.today().isoformat(),
        "fin": (date.today() + timedelta(days=30)).isoformat(),
        "users": [user.id for user in users_in_db],
        "state": ProjectStateEnum.EN_COURS.value,
    }


def test_create_project_success(client, db_session, project_data):
    """
    Vérifie qu'un projet peut être créé avec des données valides.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """

    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 200
    data = response.json()
    assert data["nom"] == project_data["nom"]
    assert data["description"] == project_data["description"]
    assert data["archived"] is False


def test_create_project_invalid_state(client, db_session, project_data):
    """
    Vérifie qu'un projet ne peut pas être créé avec un état inexistant.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """

    project_data["state"] = "Invalide"
    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid state"


def test_create_project_missing_fields(client):
    """
    Vérifie qu'un projet ne peut pas être créé si des champs obligatoires sont manquants.

    :param client: Client de test FastAPI.
    :type client: TestClient
    """
    incomplete_data = {
        "nom": "Projet Incomplet"
        # Manque description, debut, fin, state, users
    }
    response = client.post("/api/v1/projet/", json=incomplete_data)
    assert response.status_code == 422


def wtest_create_project_duplicate_name(client, db_session, project_data):
    """
    Vérifie qu'un projet ne peut pas être créé avec un nom déjà existant.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """

    project_dict = project_data.copy()
    project_dict.pop("state", None)
    project_dict["debut"] = date.fromisoformat(project_dict["debut"])
    project_dict["fin"] = date.fromisoformat(project_dict["fin"])

    existing_project = Project(**project_dict)
    db_session.add(existing_project)
    db_session.commit()

    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_create_project_invalid_dates(client, db_session, project_data):
    """
    Vérifie qu'un projet ne peut pas être créé avec une date de fin antérieure à la date de début.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """
    project_data["debut"] = (date.today() + timedelta(days=10)).isoformat()
    project_data["fin"] = date.today().isoformat()

    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 400
    assert "Can't assign those dates" in response.json()["detail"]


def test_create_project_with_users(client, db_session, project_data, users_in_db):
    """
    Vérifie qu'un projet est créé avec plusieurs utilisateurs spécifiés.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    :param users_in_db: Liste des utilisateurs de test ajoutés à la base.
    :type users_in_db: list[User]
    """
    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 200

    data = response.json()
    assert data["nom"] == project_data["nom"]
    assert data["description"] == project_data["description"]
    assert data["archived"] is False

    # Vérifier que les utilisateurs sont bien associés au projet
    project = db_session.query(Project).filter(Project.nom == project_data["nom"]).first()
    assert project is not None, "Le projet doit exister dans la base de données."

    project_users = {user.id for user in project.users}
    expected_users = {user.id for user in users_in_db}
    expected_users.add(1)  # Le créateur du projet (override_current_user)

    assert project_users == expected_users, "Tous les utilisateurs doivent être associés au projet."


def test_create_project_with_nonexistent_users(client, db_session, project_data):
    """
    Vérifie qu'un projet ne peut pas être créé si des utilisateurs spécifiés n'existent pas.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """
    project_data["users"].append(9999)  # ID inexistant

    response = client.post("/api/v1/projet/", json=project_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "One or more users not found"
