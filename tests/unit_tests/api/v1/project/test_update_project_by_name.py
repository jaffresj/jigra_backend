# tests/unit_tests/api/v1/project/test_get_project_by_name.py

"""
Module de tests pour la récupération d'un projet par son nom.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/`,
qui permet d'obtenir les informations complètes d'un projet en fonction de son nom.

## Fonctionnalités testées :
- ✅ Récupération réussie des informations d'un projet existant.
- ✅ Vérification que l'endpoint renvoie une erreur si le projet n'existe pas.

## Tests :
- `test_get_project_by_name_success` : Vérifie que la récupération d'un projet existant renvoie les bonnes informations.
- `test_get_project_by_name_not_found` : Vérifie qu'une erreur est renvoyée lorsqu'on recherche un projet inexistant.
"""
from datetime import date, timedelta

import pytest

from app.models.project import Project


@pytest.fixture
def project_for_get(db_session):
    """
    Crée un projet complet pour les tests de récupération par nom.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(
        nom="ProjetGetTest",
        description="Projet pour test de récupération",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=False,
    )
    db_session.add(project)
    db_session.commit()
    return project


def test_get_project_by_name_success(client, db_session, project_for_get):
    """
    Teste la récupération des informations complètes d'un projet existant par son nom.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_for_get: Projet créé pour le test.
    :type project_for_get: Project
    """
    response = client.get(f"/api/v1/projet/{project_for_get.nom}/")
    assert response.status_code == 200
    data = response.json()
    # Vérifier que les informations retournées correspondent au projet créé
    assert data["nom"] == project_for_get.nom
    assert data["description"] == project_for_get.description
    assert data["archived"] == project_for_get.archived
    # Selon votre implémentation, 'state' peut être None s'il n'existe pas d'association
    assert "state" in data


def test_get_project_by_name_not_found(client):
    """
    Teste la récupération des informations d'un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.get("/api/v1/projet/ProjetInexistant/")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
