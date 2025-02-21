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

## Fixtures :
- `override_current_user` : Surcharge la dépendance `current_user` pour simuler un utilisateur authentifié.
- `project_data` : Fournit des données valides pour la création d'un projet.

## Tests :
- `test_create_project_success` : Vérifie qu'un projet est correctement créé.
- `test_create_project_invalid_state` : Vérifie qu'un projet ne peut pas être créé avec un état inexistant.
- `test_create_project_missing_fields` : Vérifie qu'un projet sans tous les champs obligatoires ne peut pas être créé.
- `test_create_project_duplicate_name` : Vérifie qu'un projet avec un nom déjà existant ne peut pas être créé.
- `test_create_project_invalid_dates` : Vérifie qu'un projet avec des dates invalides ne peut pas être créé.
"""

from datetime import date, timedelta

import pytest

from app.models.project import Project
from app.models.project_state import ProjectState, ProjectStateEnum


@pytest.fixture
def project_data():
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
        "users": [],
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
    state = ProjectState(state="En cours")
    db_session.add(state)
    db_session.commit()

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
    valid_state = ProjectState(state="En cours")
    db_session.add(valid_state)
    db_session.commit()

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


def test_create_project_duplicate_name(client, db_session, project_data):
    """
    Vérifie qu'un projet ne peut pas être créé avec un nom déjà existant.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_data: Données du projet à créer.
    :type project_data: dict
    """
    state = ProjectState(state="En cours")
    db_session.add(state)
    db_session.commit()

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
