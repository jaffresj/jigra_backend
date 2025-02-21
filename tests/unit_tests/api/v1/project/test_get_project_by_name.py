# tests/unit_tests/api/v1/project/test_get_project_by_name.py

"""
Module de tests pour la récupération des informations d'un projet par son nom.

Ce module contient des tests unitaires permettant de vérifier que l'endpoint
de récupération des informations d'un projet (`/api/v1/projet/{nom}/`) fonctionne correctement.

## Fonctionnalités testées :
- ✅ Récupération réussie d'un projet existant par son nom.
- ❌ Vérification du comportement lorsque le projet n'existe pas.

## Fixtures :
- `existing_project` : Crée un projet en base pour les tests.

## Tests :
- `test_get_project_by_name_success` : Vérifie que les informations du projet sont retournées correctement.
- `test_get_project_by_name_not_found` : Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.
"""

import pytest

from app.models.project import Project


@pytest.fixture
def existing_project(db_session):
    """
    Crée un projet en base pour les tests.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetTest", description="Projet de test", archived=False)
    db_session.add(project)
    db_session.commit()
    return project


def test_get_project_by_name_success(client, db_session, existing_project):
    """
    Vérifie que les informations d'un projet existant sont retournées correctement.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param existing_project: Projet existant pour les tests.
    :type existing_project: Project
    """
    response = client.get(f"/api/v1/projet/{existing_project.nom}/")
    assert response.status_code == 200
    data = response.json()
    assert data["nom"] == existing_project.nom
    assert data["description"] == existing_project.description
    assert data["archived"] == existing_project.archived


def test_get_project_by_name_not_found(client):
    """
    Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.get("/api/v1/projet/ProjetInexistant/")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
