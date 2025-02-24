"""
Module de tests unitaires pour la suppression d'une étape d'un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/timeline_item/steps/{id}`, qui permet de supprimer
une étape d'un projet.

## Fonctionnalités testées :
- ✅ Suppression d'une étape d'un projet existant.
- ❌ Gestion du cas où le projet n'existe pas.
- ❌ Gestion du cas où l'étape n'existe pas dans le projet.

## Tests :
- `test_delete_project_step_success` : Vérifie que la suppression d'une étape d'un projet existant fonctionne.
- `test_delete_project_step_project_not_found` : Vérifie que la suppression d'une étape d'un projet inexistant renvoie une erreur 400.
- `test_delete_project_step_not_found` : Vérifie que la suppression d'une étape inexistante dans un projet renvoie une erreur 400.
"""
from datetime import date
import pytest

from app.models.project import Project
from app.models.timeline_item import TimelineItem
from app.models.timeline_item_type import TimelineItemType

@pytest.fixture
def project_with_step(db_session):
    """
    Crée un projet et lui associe une étape (de type "Step").
    """
    project = Project(nom="ProjetDeleteStepTest", description="Projet pour test de suppression d'étape")
    db_session.add(project)
    db_session.commit()

    # Créer ou récupérer le type "Step"
    step_type = db_session.query(TimelineItemType).filter(TimelineItemType.nom == "Step").first()
    if not step_type:
        step_type = TimelineItemType(nom="Step")
        db_session.add(step_type)
        db_session.commit()

    # Créer une étape associée au projet
    step = TimelineItem(
        nom="Étape à supprimer",
        date=date.today(),
        description="Étape pour test de suppression",
        project_fk=project.id,
        timeline_item_type_fk=step_type.id,
    )
    db_session.add(step)
    db_session.commit()

    return project, step

def test_delete_project_step_success(client, db_session, project_with_step):
    project, step = project_with_step
    response = client.delete(f"/api/v1/projet/{project.nom}/timeline_item/steps/{step.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "Step deleted"
    # Vérifier que l'étape a bien été supprimée
    deleted_step = db_session.query(TimelineItem).filter(TimelineItem.id == step.id).first()
    assert deleted_step is None

def test_delete_project_step_project_not_found(client):
    response = client.delete("/api/v1/projet/ProjetInexistant/timeline_item/steps/1")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"

def test_delete_project_step_not_found(client, db_session, project_with_step):
    project, step = project_with_step
    non_existing_step_id = step.id + 999
    response = client.delete(f"/api/v1/projet/{project.nom}/timeline_item/steps/{non_existing_step_id}")
    assert response.status_code == 400
    assert response.json()["detail"] == "Step not found in this project"
