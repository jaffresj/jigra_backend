# tests/unit_tests/api/v1/project/test_archive_project.py

"""
Module de tests pour l'archivage des projets.

Ce module contient des tests unitaires permettant de vérifier que l'archivage d'un projet
fonctionne correctement via les endpoints FastAPI.

## Fonctionnalités testées :
- ✅ Un projet existant peut être archivé avec succès.
- ❌ Une tentative d'archivage d'un projet inexistant entraîne une erreur.

## Fixtures :
- `project_for_archive` : Crée un projet non archivé à utiliser pour les tests d'archivage.

## Tests :
- `test_archive_project_success` : Vérifie que l'archivage d'un projet existant fonctionne correctement.
- `test_archive_project_not_found` : Vérifie qu'on ne peut pas archiver un projet inexistant.
"""

from datetime import date, timedelta

import pytest

from app.models.project import Project


@pytest.fixture
def project_for_archive(db_session):
    """
    Crée un projet non archivé pour les tests d'archivage.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Le projet créé.
    :rtype: Project
    """
    project = Project(
        nom="ProjetArchiveTest",
        description="Projet pour test d'archivage",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=False,
    )
    db_session.add(project)
    db_session.commit()
    return project


def test_archive_project_success(client, db_session, project_for_archive):
    """
    Teste l'archivage réussi d'un projet existant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param project_for_archive: Projet à archiver.
    :type project_for_archive: Project
    """
    project = project_for_archive
    response = client.put(f"/api/v1/projet/{project.nom}/archive")
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "Project archived"

    # Rafraîchir le projet et vérifier que l'attribut "archived" est bien True
    refreshed_project = db_session.query(Project).filter(Project.nom == project.nom).first()
    assert refreshed_project.archived is True


def test_archive_project_not_found(client):
    """
    Teste l'archivage d'un projet inexistant.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    """
    response = client.put("/api/v1/projet/ProjetInexistant/archive")
    assert response.status_code == 400
    assert response.json()["detail"] == "Can't find this project"
