# tests/unit_tests/api/v1/project/test_delete_project_step.py

"""
Module de tests pour la suppression d'étapes d'un projet.

Ce module contient des tests unitaires permettant de vérifier que la suppression
d'une étape (`TimelineItem`) d'un projet fonctionne correctement via les endpoints FastAPI.

## Fonctionnalités testées :
- ✅ Suppression réussie d'une étape existante d'un projet.
- ❌ Tentative de suppression d'une étape d'un projet inexistant.
- ❌ Tentative de suppression d'une étape inexistante dans un projet existant.

## Fixtures :
- `project_with_step` : Crée un projet avec une étape de type "Step" associée.

## Tests :
- `test_delete_project_step_success` : Vérifie qu'une étape peut être supprimée avec succès.
- `test_delete_project_step_project_not_found` : Vérifie qu'on ne peut pas supprimer une étape d'un projet inexistant.
- `test_delete_project_step_not_found` : Vérifie qu'on ne peut pas supprimer une étape
    inexistante dans un projet existant.
"""

from datetime import date

import pytest

from app.models.project import Project
from app.models.timeline_item import TimelineItem
from app.models.timeline_item_type import TimelineItemType


@pytest.fixture
def project_with_step(db_session):
    """
    Crée un projet et y associe une étape (TimelineItem) de type "Step".

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Tuple contenant le projet créé et l'étape associée.
    :rtype: tuple(Project, TimelineItem)
    """
    # Créer un projet
    project = Project(
        nom="ProjetDeleteStepTest", description="Projet pour test de suppression d'étape"
    )
    db_session.add(project)
    db_session.commit()

    # Créer le type "Step" s'il n'existe pas déjà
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
    """
    Teste la suppression réussie d'une étape d'un projet existant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_with_step: Tuple contenant (projet, étape).
    :type project_with_step: tuple(Project, TimelineItem)
    """
    project, step = project_with_step
    response = client.delete(f"/api/v1/projet/{project.nom}/timeline_item/steps/{step.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "Step deleted"
    # Vérifier que l'étape a bien été supprimée en base
    deleted_step = db_session.query(TimelineItem).filter(TimelineItem.id == step.id).first()
    assert deleted_step is None


def test_delete_project_step_project_not_found(client):
    """
    Teste la suppression d'une étape pour un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.delete("/api/v1/projet/ProjetInexistant/timeline_item/steps/1")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_delete_project_step_not_found(client, db_session, project_with_step):
    """
    Teste la suppression d'une étape inexistante dans un projet existant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_with_step: Tuple contenant (projet, étape) pour le test.
    :type project_with_step: tuple(Project, TimelineItem)
    """
    project, step = project_with_step
    # Utiliser un ID d'étape inexistant
    non_existing_step_id = step.id + 999
    response = client.delete(
        f"/api/v1/projet/{project.nom}/timeline_item/steps/{non_existing_step_id}"
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Step not found in this project"
