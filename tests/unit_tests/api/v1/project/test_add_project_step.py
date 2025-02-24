"""
Module de tests pour l'ajout d'une "step" à un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/timeline_item/steps`, qui permet d'ajouter une étape
à un projet.

## Fonctionnalités testées :
- ✅ Ajout d'une étape à un projet existant.
- ❌ Gestion du cas où le projet n'existe pas.

## Tests :
- `test_add_project_step_success` : Vérifie que l'ajout d'une étape à un projet existant fonctionne.
- `test_add_project_step_project_not_found` : Vérifie que l'ajout d'une étape à un projet inexistant renvoie une erreur 400.
"""
from datetime import date
import pytest

from app.models.project import Project
from app.models.timeline_item_type import TimelineItemType, TimelineItemTypeEnum

@pytest.fixture
def project_for_deadline(db_session):
    """
    Crée un projet pour tester l'ajout d'une "Deadline".
    """
    project = Project(nom="ProjetDeadlineTest", description="Projet pour test d'une deadline")
    db_session.add(project)
    db_session.commit()
    return project

@pytest.fixture
def timeline_item_type_deadline(db_session):
    """
    Crée un type d'élément de timeline pour "Deadline".
    Correction : on utilise l'attribut 'nom' (et non 'state').
    """
    deadline_type = TimelineItemType(nom=TimelineItemTypeEnum.DEADLINE)
    db_session.add(deadline_type)
    db_session.commit()
    return deadline_type

@pytest.fixture
def deadline_data():
    """
    Fournit des données valides pour la création d'une "Deadline".
    """
    return {
        "nom": "Deadline de Test",
        "date": date.today().isoformat(),
        "description": "Échéance importante du projet",
    }

def test_add_project_deadline_success(client, db_session, project_for_deadline, timeline_item_type_deadline, deadline_data):
    response = client.post(
        f"/api/v1/projet/{project_for_deadline.nom}/timeline_item/steps",
        json=deadline_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nom"] == deadline_data["nom"]
    assert data["description"] == deadline_data["description"]
    assert data["date"] == deadline_data["date"]

def test_add_project_deadline_project_not_found(client, deadline_data):
    response = client.post("/api/v1/projet/ProjetInexistant/timeline_item/steps", json=deadline_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"

def test_add_project_deadline_type_not_found(client, db_session, project_for_deadline, deadline_data):
    # Supprimer le type "Deadline" de la base
    db_session.query(TimelineItemType).filter(
        TimelineItemType.nom == TimelineItemTypeEnum.DEADLINE
    ).delete()
    db_session.commit()

    response = client.post(
        f"/api/v1/projet/{project_for_deadline.nom}/timeline_item/steps",
        json=deadline_data
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Timeline item type 'Deadline' not found"
