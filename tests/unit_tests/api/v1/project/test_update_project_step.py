# tests/unit_tests/api/v1/project/test_update_project_step.py

"""
Module de tests pour la mise à jour d'une étape (TimelineItem) d'un projet.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/timeline_item/steps/{step_id}`,
permettant de modifier une étape existante dans un projet.

## Fonctionnalités testées :
- ✅ Mise à jour réussie d'une étape d'un projet existant.
- ✅ Gestion des erreurs lorsque le projet est introuvable.
- ✅ Gestion des erreurs lorsque l'étape spécifiée n'appartient pas au projet.

## Tests :
- `test_update_project_step_success` : Vérifie que la mise à jour d'une étape existante fonctionne correctement.
- `test_update_project_step_project_not_found` : Vérifie qu'une erreur est renvoyée lorsque le projet est inexistant.
- `test_update_project_step_not_in_project` : Vérifie qu'une erreur est renvoyée lorsqu'on tente de modifier une étape
    qui n'appartient pas au projet.
"""

from datetime import date

import pytest

from app.models.project import Project
from app.models.timeline_item import TimelineItem
from app.models.timeline_item_type import TimelineItemType


@pytest.fixture
def project_and_step(db_session):
    """
    Crée un projet et y associe une étape (TimelineItem) de type "Step".

    :param db_session: Session SQLAlchemy de test.
    :return: Tuple (project, step_item) créés en base.
    """
    # Créer un projet
    project = Project(nom="ProjetUpdateStepTest", description="Projet pour mise à jour d'étape")
    db_session.add(project)
    db_session.commit()

    # Créer le type "Step" s'il n'existe pas déjà
    step_type = db_session.query(TimelineItemType).filter(TimelineItemType.nom == "Step").first()
    if not step_type:
        step_type = TimelineItemType(nom="Step")
        db_session.add(step_type)
        db_session.commit()

    # Créer une étape (TimelineItem) de type "Step"
    step_item = TimelineItem(
        nom="Étape Initiale",
        date=date.today(),
        description="Description initiale",
        project_fk=project.id,
        timeline_item_type_fk=step_type.id,
    )
    db_session.add(step_item)
    db_session.commit()

    return project, step_item


def test_update_project_step_success(client, db_session, project_and_step):
    """
    Teste la mise à jour réussie d'une étape existante dans un projet.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :param project_and_step: Tuple (projet, étape) pour le test.
    """
    project, step_item = project_and_step

    payload = {
        "nom": "Étape Mise à jour",
        "description": "Description modifiée",
        # La date reste inchangée
    }
    response = client.put(
        f"/api/v1/projet/{project.nom}/timeline_item/steps/{step_item.id}", json=payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == step_item.id
    assert data["nom"] == payload["nom"]
    assert data["description"] == payload["description"]
    assert data["date"] == step_item.date.isoformat()


def test_update_project_step_project_not_found(client):
    """
    Teste la mise à jour d'une étape dans un projet inexistant.

    :param client: Instance du client de test FastAPI.
    """
    payload = {"nom": "Nouvelle Étape"}
    response = client.put("/api/v1/projet/ProjetInexistant/timeline_item/steps/1", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_update_project_step_not_in_project(client, db_session, project_and_step):
    """
    Teste la mise à jour d'une étape dont l'ID n'appartient pas au projet.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :param project_and_step: Tuple (projet, étape) pour le test.
    """
    project, step_item = project_and_step
    # On utilise un ID inexistant
    non_existing_step_id = step_item.id + 999
    payload = {"nom": "Étape Fantôme"}
    response = client.put(
        f"/api/v1/projet/{project.nom}/timeline_item/steps/{non_existing_step_id}", json=payload
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Step not found in this project"
