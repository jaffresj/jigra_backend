# tests/unit_tests/api/v1/project/test_get_project_state.py

"""
Module de tests pour la récupération de l'état d'un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/state`, qui permet d'obtenir l'état actuel d'un projet.

## Fonctionnalités testées :
- ✅ Récupération réussie de l'état d'un projet existant.
- ❌ Gestion du cas où le projet n'existe pas.
- ❌ Gestion du cas où le projet n'a pas d'état défini.

## Tests :
- `test_get_project_state_success` : Vérifie que l'état d'un projet existant est retourné correctement.
- `test_get_project_state_not_found` : Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.
- `test_get_project_state_no_state` : Vérifie que l'endpoint retourne `None` si le projet n'a pas d'état associé.
"""

import pytest

from app.models.project import Project
from app.models.project_state import ProjectState, ProjectStateEnum
from app.models.project_state_association import ProjectStateAssociation


@pytest.fixture
def project_with_state(db_session):
    """
    Crée un projet avec un état associé.

    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :return: Nom du projet et état associé.
    :rtype: Tuple[str, str]
    """
    # Ajouter un état valide
    state = ProjectState(state=ProjectStateEnum.EN_COURS.value)
    db_session.add(state)
    db_session.commit()

    # Créer un projet
    project = Project(nom="ProjetTest", description="Projet de test")
    db_session.add(project)
    db_session.commit()

    # Associer le projet à l'état
    association = ProjectStateAssociation(
        project_fk=project.id, state_fk=state.state  # Utiliser la valeur de l'Enum
    )
    db_session.add(association)
    db_session.commit()

    return project.nom, state.state


def test_get_project_state_success(client, db_session, project_with_state):
    """
    Vérifie que l'état d'un projet existant est retourné correctement.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    :param project_with_state: Tuple contenant (nom du projet, état).
    :type project_with_state: tuple
    """
    project_name, expected_state = project_with_state

    response = client.get(f"/api/v1/projet/{project_name}/state")
    assert response.status_code == 200
    assert response.json()["state"] == expected_state


def test_get_project_state_not_found(client):
    """
    Vérifie que la tentative de récupération de l'état d'un projet inexistant retourne une erreur 400.

    :param client: Client de test FastAPI.
    :type client: TestClient
    """
    response = client.get("/api/v1/projet/ProjetInexistant/state")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"


def test_get_project_state_no_state(client, db_session):
    """
    Vérifie que la tentative de récupération de l'état d'un projet sans état associé retourne `None`.

    :param client: Client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    """
    # Créer un projet sans état associé
    project = Project(nom="ProjetSansEtat", description="Projet sans état")
    db_session.add(project)
    db_session.commit()

    response = client.get(f"/api/v1/projet/{project.nom}/state")
    assert response.status_code == 200
    assert response.json()["state"] is None  # L'état est `None` si non défini
