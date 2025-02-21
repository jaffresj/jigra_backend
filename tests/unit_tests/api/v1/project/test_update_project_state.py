# tests/unit_tests/api/v1/project/test_update_project_state.py

"""
Module de tests pour la mise à jour de l'état d'un projet.

Ce module contient des tests unitaires pour l'endpoint `/api/v1/projet/{nom}/state`,
permettant de modifier l'état d'un projet en fonction de son nom.

## Fonctionnalités testées :
- ✅ Mise à jour réussie de l'état d'un projet ayant déjà une association d'état existante.
- ✅ Mise à jour réussie de l'état d'un projet sans association d'état existante.
- ✅ Gestion des erreurs lorsque le projet est introuvable.
- ✅ Gestion des erreurs lorsqu'un état invalide est fourni.

## Tests :
- `test_update_project_state_success_existing_association` : Vérifie que la mise à jour d'un projet
    avec un état existant fonctionne correctement.
- `test_update_project_state_success_no_existing_association` : Vérifie qu'un projet sans état initial
    peut se voir attribuer un état.
- `test_update_project_state_project_not_found` : Vérifie qu'une erreur est renvoyée lorsque le projet est inexistant.
- `test_update_project_state_invalid_state` : Vérifie qu'une erreur est renvoyée lorsqu'un état invalide est fourni.
"""


import pytest

from app.models.project import Project
from app.models.project_state import ProjectState, ProjectStateEnum
from app.models.project_state_association import ProjectStateAssociation


@pytest.fixture
def project_without_state(db_session):
    """
    Crée un projet sans association d'état.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(nom="ProjetSansEtat", description="Projet sans état")
    db_session.add(project)
    db_session.commit()
    return project


@pytest.fixture
def project_with_state(db_session):
    """
    Crée un projet avec une association d'état existante.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Tuple contenant (projet, état initial).
    :rtype: tuple(Project, str)
    """
    # Ajouter un état initial dans la table ProjectState
    state_initial = ProjectState(state=ProjectStateEnum.EN_COURS.value)
    db_session.add(state_initial)
    db_session.commit()

    # Créer le projet
    project = Project(nom="ProjetAvecEtat", description="Projet avec état initial")
    db_session.add(project)
    db_session.commit()

    # Créer l'association entre le projet et l'état
    association = ProjectStateAssociation(project_fk=project.id, state_fk=state_initial.state)
    db_session.add(association)
    db_session.commit()

    return project, state_initial.state


def test_update_project_state_success_existing_association(client, db_session, project_with_state):
    """
    Teste la mise à jour de l'état d'un projet ayant déjà une association d'état existante.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_state: Tuple contenant (projet, état initial).
    :type project_with_state: tuple(Project, str)
    """
    project, old_state = project_with_state

    # Ajouter un nouvel état valide dans la table ProjectState
    new_state_value = ProjectStateEnum.TERMINE.value
    new_state = ProjectState(state=new_state_value)
    db_session.add(new_state)
    db_session.commit()

    payload = {"state": new_state_value}
    response = client.put(f"/api/v1/projet/{project.nom}/state", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["state"] == new_state_value


def test_update_project_state_success_no_existing_association(
    client, db_session, project_without_state
):
    """
    Teste la mise à jour de l'état d'un projet sans association d'état existante.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_without_state: Projet sans état associé.
    :type project_without_state: Project
    """
    # Ajouter un nouvel état valide dans la table ProjectState
    new_state_value = ProjectStateEnum.TERMINE.value
    new_state = ProjectState(state=new_state_value)
    db_session.add(new_state)
    db_session.commit()

    payload = {"state": new_state_value}
    response = client.put(f"/api/v1/projet/{project_without_state.nom}/state", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["state"] == new_state_value


def test_update_project_state_project_not_found(client):
    """
    Teste la mise à jour de l'état pour un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    payload = {"state": ProjectStateEnum.EN_COURS.value}
    response = client.put("/api/v1/projet/ProjetInexistant/state", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_update_project_state_invalid_state(client, db_session, project_without_state):
    """
    Teste la mise à jour de l'état d'un projet avec un état invalide.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_without_state: Projet sans état associé.
    :type project_without_state: Project
    """
    # Utiliser un état invalide
    payload = {"state": "Inexistant"}
    response = client.put(f"/api/v1/projet/{project_without_state.nom}/state", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid state"
