"""
Module de tests unitaires pour l'ajout d'une étape à un projet.

Ce module contient des tests unitaires permettant de vérifier que l'ajout d'une étape
à un projet fonctionne correctement en respectant les règles de gestion.

## Fonctionnalités testées :
- ✅ Un administrateur peut ajouter une étape à un projet.
- ❌ Un administrateur ne peut pas ajouter une étape à un projet inexistant.
- ❌ Un administrateur ne peut pas ajouter une étape si le type d'élément de timeline n'existe pas.

## Fixtures :
- `project_for_step` : Crée un projet pour tester l'ajout d'une étape.
- `timeline_item_type_reunion` : Crée un type d'élément de timeline pour "Réunion".
- `step_data` : Fournit des données valides pour la création d'une étape.

## Tests :
- `test_add_project_step_success` : Vérifie qu'une étape peut être ajoutée avec succès à un projet existant.
- `test_add_project_step_project_not_found` : Vérifie qu'on ne peut pas ajouter une étape à un projet inexistant.
- `test_add_project_step_type_not_found` : Vérifie qu'on ne peut pas ajouter une étape si le type d'élément de timeline n'existe pas en base.
"""
from datetime import date
import pytest
from app.models.project import Project
from app.models.timeline_item_type import TimelineItemType, TimelineItemTypeEnum
from app.models.timeline_item import TimelineItem

@pytest.fixture
def project_for_step(db_session):
    """
    Crée un projet pour tester l'ajout d'une étape.

    :param db_session: Session SQLAlchemy de test.
    :return: Projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetTestStep", description="Projet pour test d'ajout d'étape")
    db_session.add(project)
    db_session.commit()
    return project

@pytest.fixture
def timeline_item_type_reunion(db_session):
    """
    Récupère ou crée le type d'élément de timeline pour "Réunion".

    :param db_session: Session SQLAlchemy de test.
    :return: Instance de TimelineItemType pour "Réunion".
    :rtype: TimelineItemType
    """
    type_reunion = db_session.query(TimelineItemType).filter(TimelineItemType.nom == "Réunion").first()
    if not type_reunion:
        type_reunion = TimelineItemType(nom="Réunion")
        db_session.add(type_reunion)
        db_session.commit()
    return type_reunion

@pytest.fixture
def step_data():
    """
    Fournit des données valides pour la création d'une étape.

    :return: Dictionnaire contenant les données de l'étape.
    :rtype: dict
    """
    return {
        "type": "Réunion",  # correspond à TimelineItemTypeEnum.REUNION
        "nom": "T1",
        "date": date.today().isoformat(),
        "description": "Description de T1"
    }

def test_add_project_step_success(client, db_session, project_for_step, timeline_item_type_reunion, step_data):
    """
    Vérifie qu'une étape peut être ajoutée avec succès à un projet existant.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy de test.
    :param project_for_step: Projet existant.
    :param timeline_item_type_reunion: Type d'élément de timeline pour "Réunion".
    :param step_data: Données valides pour la création de l'étape.
    """
    response = client.post(
        f"/api/v1/projet/{project_for_step.nom}/timeline_item/steps",
        json=step_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nom"] == step_data["nom"]
    assert data["description"] == step_data["description"]
    assert data["date"] == step_data["date"]

    # Vérifier que l'étape a bien été enregistrée en base avec le bon type
    step_in_db = db_session.query(TimelineItem).filter(TimelineItem.id == data["id"]).first()
    assert step_in_db is not None
    assert step_in_db.timeline_item_type_fk == timeline_item_type_reunion.id

def test_add_project_step_project_not_found(client, step_data):
    """
    Vérifie qu'on ne peut pas ajouter une étape à un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :param step_data: Données valides pour la création de l'étape.
    """
    response = client.post(
        f"/api/v1/projet/ProjetInexistant/timeline_item/steps",
        json=step_data
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"

def test_add_project_step_type_not_found(client, db_session, project_for_step, step_data):
    """
    Vérifie qu'on ne peut pas ajouter une étape si le type d'élément de timeline n'existe pas en base.

    :param client: Instance du client de test FastAPI.
    :param db_session: Session SQLAlchemy de test.
    :param project_for_step: Projet existant.
    :param step_data: Données valides pour la création de l'étape.
    """
    # Supprimer tous les types correspondant au type fourni dans les données
    db_session.query(TimelineItemType).filter(
        TimelineItemType.nom == step_data["type"]
    ).delete()
    db_session.commit()

    response = client.post(
        f"/api/v1/projet/{project_for_step.nom}/timeline_item/steps",
        json=step_data
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Timeline item type not found"