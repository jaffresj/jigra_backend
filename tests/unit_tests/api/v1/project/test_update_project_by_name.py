"""
Module de tests pour la mise à jour d'un projet via PUT /api/v1/projet/{nom}/.
Ce module contient des tests unitaires pour vérifier le comportement de l'endpoint update_project_by_name,
notamment concernant la mise à jour de la propriété 'state' via le setter ajouté dans le modèle et la mise à jour du
 champ 'archived'.

Fonctionnalités testées :
- Mise à jour réussie d'un projet incluant la modification des champs 'state' et 'archived'.
- Mise à jour réussie d'un projet sans modification du champ 'state'.
- Vérification que les champs sont correctement traités dans la réponse.
"""

import pytest
from datetime import date, timedelta
from app.models.project import Project
from app.models.project_state import ProjectStateEnum


@pytest.fixture
def test_project(db_session):
    """
    Crée un projet de test pour vérifier la mise à jour via l'endpoint update_project_by_name.

    :param db_session: Session SQLAlchemy de test.
    :return: Instance du projet créé.
    """
    project = Project(
        nom="TestProject",
        description="Description initiale",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=False,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    return project


def test_update_project_by_name_with_state_success(client, db_session, test_project):
    """
    Teste la mise à jour d'un projet incluant la modification de la propriété 'state'
    et du champ 'archived'. Le payload envoie le champ 'state' avec la valeur "Terminé" et
    'archived' à True. Le setter du modèle doit mettre à jour l'association correspondante et
    l'endpoint doit renvoyer la nouvelle valeur de 'archived'.
    """
    payload = {
        "description": "Nouvelle description",
        "debut": "2025-02-20",
        "fin": "2025-03-20",
        "archived": True,
        "state": ProjectStateEnum.TERMINE.value,  # Par exemple "Terminé"
    }
    response = client.put(f"/api/v1/projet/{test_project.nom}/", json=payload)
    assert response.status_code == 200, f"Réponse: {response.text}"
    data = response.json()
    # Vérifier que les autres champs ont été mis à jour
    assert data["description"] == "Nouvelle description"
    assert data["archived"] is True
    # Vérifier que le setter a bien mis à jour l'état du projet
    assert data["state"] == ProjectStateEnum.TERMINE.value


def test_update_project_by_name_without_state_success(client, db_session, test_project):
    """
    Teste la mise à jour d'un projet sans modification de la propriété 'state'.
    Ici, le payload n'inclut pas le champ 'state'. Ainsi, l'état ne doit pas être modifié et reste None (ou inchangé).
    """
    payload = {
        "description": "Autre description",
        "archived": False,
    }
    response = client.put(f"/api/v1/projet/{test_project.nom}/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["description"] == "Autre description"
    # Si le champ 'state' n'est pas présent dans le payload, il reste None (ou sa valeur antérieure)
    assert data.get("state") is None
