# tests/unit_tests/api/v1/project/test_get_project_steps.py

"""
Module de tests pour la récupération des étapes d'un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/etape`, qui permet d'obtenir la liste des étapes d'un projet.

## Fonctionnalités testées :
- ✅ Récupération réussie des étapes d'un projet existant avec étapes définies.
- ✅ Gestion du cas où un projet existe mais ne possède aucune étape.
- ❌ Gestion du cas où le projet n'existe pas.

## Tests :
- `test_get_project_steps_success_with_steps` : Vérifie que l'endpoint retourne la liste des étapes
    pour un projet ayant des étapes.
- `test_get_project_steps_success_no_steps` : Vérifie que l'endpoint retourne une liste vide si le projet
    ne possède pas d'étapes.
- `test_get_project_steps_project_not_found` : Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.
"""

import pytest

from app.models.project import Project


@pytest.fixture
def project_without_steps(db_session):
    """
    Crée un projet sans étapes définies.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetSansEtapes", description="Projet sans étapes")
    db_session.add(project)
    db_session.commit()
    return project


@pytest.fixture
def project_with_steps(db_session):
    """
    Crée un projet avec des étapes définies.
    Pour ce test, nous simulons les étapes en assignant directement une liste à l'attribut ``steps``.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Tuple contenant (le projet créé, la liste d'étapes attendue).
    :rtype: tuple(Project, list)
    """
    project = Project(nom="ProjetAvecEtapes", description="Projet avec étapes")
    db_session.add(project)
    db_session.commit()
    # Simuler des étapes : dans un vrai cas, ce serait un ensemble d'objets d'un modèle Step.
    dummy_steps = [{"nom": "Étape 1"}, {"nom": "Étape 2"}]
    # Ici, nous assignons directement l'attribut "steps" pour le test.
    project.steps = dummy_steps
    return project, dummy_steps


def test_get_project_steps_success_with_steps(client, db_session, project_with_steps):
    """
    Vérifie la récupération des étapes d'un projet existant avec étapes définies.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_steps: Tuple contenant (projet, liste d'étapes).
    :type project_with_steps: tuple(Project, list)
    """
    project, expected_steps = project_with_steps
    response = client.get(f"/api/v1/projet/{project.nom}/etape")
    assert response.status_code == 200
    data = response.json()
    assert "etapes" in data
    assert data["etapes"] == expected_steps


def test_get_project_steps_success_no_steps(client, db_session, project_without_steps):
    """
    Vérifie la récupération des étapes d'un projet existant sans étapes définies.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_without_steps: Projet sans étapes associées.
    :type project_without_steps: Project
    """
    response = client.get(f"/api/v1/projet/{project_without_steps.nom}/etape")
    assert response.status_code == 200
    data = response.json()
    assert "etapes" in data
    # Par défaut, si l'attribut "steps" n'est pas défini, on renvoie une liste vide.
    assert data["etapes"] == []


def test_get_project_steps_project_not_found(client):
    """
    Vérifie que la tentative de récupération des étapes pour un projet inexistant renvoie une erreur.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.get("/api/v1/projet/ProjetInexistant/etape")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
