# tests/unit_tests/api/v1/project/test_add_project_step.py

"""
Module de tests pour l'ajout d'étapes à un projet.

Ce module contient des tests unitaires pour vérifier l'ajout d'une étape (`Step`)
dans la timeline d'un projet à l'aide des endpoints FastAPI.

## Fonctionnalités testées :
- ✅ Ajout réussi d'une étape à un projet existant.
- ❌ Tentative d'ajout d'une étape à un projet inexistant.
- ❌ Tentative d'ajout d'une étape lorsque le type `Step` n'est pas défini en base.

## Fixtures :
- `project_for_step` : Crée un projet pour tester l'ajout d'une étape.
- `timeline_item_type_step` : Crée un type d'élément de timeline "Step".
- `step_data` : Fournit des données valides pour la création d'une étape.

## Tests :
- `test_add_project_step_success` : Vérifie l'ajout correct d'une étape.
- `test_add_project_step_project_not_found` : Vérifie l'erreur lors de l'ajout d'une étape à un projet inexistant.
- `test_add_project_step_timeline_item_type_not_found` : Vérifie l'erreur lorsque le type `Step` est absent.
"""

from datetime import date

import pytest

from app.models.project import Project
from app.models.timeline_item_type import TimelineItemType


@pytest.fixture
def project_for_step(db_session):
    """
    Crée un projet pour tester l'ajout d'une étape.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetStepTest", description="Projet pour test d'étape")
    db_session.add(project)
    db_session.commit()
    return project


@pytest.fixture
def timeline_item_type_step(db_session):
    """
    Crée un type d'élément de timeline nommé "Step".

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Le type d'élément créé.
    :rtype: TimelineItemType
    """
    timeline_item_type = TimelineItemType(nom="Step")
    db_session.add(timeline_item_type)
    db_session.commit()
    return timeline_item_type


@pytest.fixture
def step_data():
    """
    Fournit des données valides pour la création d'une étape.

    :return: Dictionnaire contenant les données de l'étape.
    :rtype: dict
    """
    return {
        "nom": "Étape 1",
        "date": date.today().isoformat(),
        "description": "Première étape du projet",
    }


def test_add_project_step_success(
    client, db_session, project_for_step, timeline_item_type_step, step_data
):
    """
    Teste l'ajout réussi d'une étape à un projet existant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_for_step: Projet auquel l'étape sera ajoutée.
    :type project_for_step: Project
    :param timeline_item_type_step: Type d'élément de timeline "Step" existant.
    :type timeline_item_type_step: TimelineItemType
    :param step_data: Données de l'étape à créer.
    :type step_data: dict
    """
    response = client.post(
        f"/api/v1/projet/{project_for_step.nom}/timeline_item/steps", json=step_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nom"] == step_data["nom"]
    assert data["description"] == step_data["description"]
    assert data["date"] == step_data["date"]


def test_add_project_step_project_not_found(client, step_data):
    """
    Teste l'ajout d'une étape pour un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param step_data: Données de l'étape à créer.
    :type step_data: dict
    """
    response = client.post("/api/v1/projet/ProjetInexistant/timeline_item/steps", json=step_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_add_project_step_timeline_item_type_not_found(
    client, db_session, project_for_step, step_data
):
    """
    Teste l'ajout d'une étape lorsque le type d'élément "Step" n'existe pas.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_for_step: Projet auquel l'étape serait ajoutée.
    :type project_for_step: Project
    :param step_data: Données de l'étape à créer.
    :type step_data: dict
    """
    # S'assurer qu'il n'existe aucun type d'élément "Step"
    db_session.query(TimelineItemType).filter(TimelineItemType.nom == "Step").delete()
    db_session.commit()

    response = client.post(
        f"/api/v1/projet/{project_for_step.nom}/timeline_item/steps", json=step_data
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Timeline item type 'Step' not found"
