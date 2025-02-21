# tests/unit_tests/api/v1/project/test_get_project_name.py

"""
Module de tests pour la récupération du nom d'un projet.

Ce module contient des tests unitaires permettant de vérifier le bon fonctionnement
de l'endpoint `/api/v1/projet/{nom}/nom`, qui renvoie uniquement le nom d'un projet.

## Fonctionnalités testées :
- ✅ Récupération réussie du nom d'un projet existant.
- ❌ Vérification du comportement lorsque le projet n'existe pas.

## Tests :
- `test_get_project_name_success` : Vérifie que le nom d'un projet existant est retourné correctement.
- `test_get_project_name_not_found` : Vérifie que l'endpoint renvoie une erreur 400 si le projet n'existe pas.
"""

from app.models.project import Project


def test_get_project_name_success(client, db_session):
    """
    Teste la récupération du nom d'un projet existant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy de test.
    :type db_session: Session
    """
    # Créer un projet en base
    project = Project(nom="ProjetNomTest", description="Test de récupération du nom")
    db_session.add(project)
    db_session.commit()

    # Appeler l'endpoint pour récupérer le nom
    response = client.get(f"/api/v1/projet/{project.nom}/nom")
    assert response.status_code == 200
    data = response.json()
    assert "nom" in data
    assert data["nom"] == project.nom


def test_get_project_name_not_found(client):
    """
    Teste la récupération du nom pour un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    # Appeler l'endpoint avec un nom de projet inexistant
    response = client.get("/api/v1/projet/ProjetInexistant/nom")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
