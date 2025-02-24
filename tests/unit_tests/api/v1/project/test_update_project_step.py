"""
Module de tests pour la mise à jour d'une étape d'un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/timeline_item/steps/{id}`, qui permet de mettre à jour
une étape d'un projet.

## Fonctionnalités testées :
- ✅ Mise à jour d'une étape d'un projet existant.
- ❌ Gestion du cas où le projet n'existe pas.
- ❌ Gestion du cas où l'étape n'existe pas dans le projet.

## Tests :
- `test_update_project_step_success` : Vérifie que la mise à jour d'une étape d'un projet existant fonctionne.
- `test_update_project_step_project_not_found` : Vérifie que la mise à jour d'une étape d'un projet inexistant renvoie une erreur 400.
- `test_update_project_step_not_in_project` : Vérifie que la mise à jour d'une étape inexistante dans un projet renvoie une erreur 400.
"""
from datetime import date
import pytest
from app.models.project import Project
from app.models.timeline_item import TimelineItem
from app.models.timeline_item_type import TimelineItemType

@pytest.fixture
def project_and_step(db_session):
    """
    Crée un projet et y associe une étape (de type "Step").
    """
    project = Project(nom="ProjetUpdateStepTest", description="Projet pour mise à jour d'étape")
    db_session.add(project)
    db_session.commit()

    # Créer ou récupérer le type "Step"
    step_type = db_session.query(TimelineItemType).filter(TimelineItemType.nom == "Step").first()
    if not step_type:
        step_type = TimelineItemType(nom="Step")
        db_session.add(step_type)
        db_session.commit()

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
    project, step_item = project_and_step
    payload = {
        "nom": "Étape Mise à jour",
        "description": "Description modifiée",
        # La date reste inchangée
    }
    response = client.put(
        f"/api/v1/projet/{project.nom}/timeline_item/steps/{step_item.id}",
        json=payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == step_item.id
    assert data["nom"] == payload["nom"]
    assert data["description"] == payload["description"]
    assert data["date"] == step_item.date.isoformat()

def test_update_project_step_project_not_found(client):
    payload = {"nom": "Nouvelle Étape"}
    response = client.put("/api/v1/projet/ProjetInexistant/timeline_item/steps/1", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"

def test_update_project_step_not_in_project(client, db_session, project_and_step):
    project, step_item = project_and_step
    non_existing_step_id = step_item.id + 999
    payload = {"nom": "Étape Fantôme"}
    response = client.put(
        f"/api/v1/projet/{project.nom}/timeline_item/steps/{non_existing_step_id}",
        json=payload
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Step not found in this project"
