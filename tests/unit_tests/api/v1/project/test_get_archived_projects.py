# tests/unit_tests/api/v1/project/test_get_archived_projects.py

"""
Module de tests pour la récupération des projets archivés.

Ce module contient des tests unitaires permettant de vérifier que l'endpoint
de récupération des projets archivés (`/api/v1/projet/archived`) fonctionne correctement.

## Fonctionnalités testées :
- ✅ Récupération réussie des projets archivés.
- ✅ Vérification que seuls les projets archivés sont renvoyés.
- ❌ Vérification du comportement lorsque la liste des projets archivés est vide.

## Fixtures :
- `archived_projects_setup` : Crée plusieurs projets (archivés et actifs) pour les tests.

## Tests :
- `test_get_archived_projects_success` : Vérifie que seuls les projets archivés sont retournés.
- `test_get_archived_projects_empty` : Vérifie que l'endpoint renvoie une liste vide si aucun projet archivé n'existe.
"""

from datetime import date, timedelta

import pytest

from app.models.project import Project


@pytest.fixture
def archived_projects_setup(db_session):
    """
    Crée plusieurs projets archivés et actifs pour tester l'endpoint
    de récupération des projets archivés.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Tuple contenant (liste de projets archivés, liste de projets actifs).
    :rtype: tuple(list[Project], list[Project])
    """
    # Créer deux projets archivés (archived == True)
    project1 = Project(
        nom="Projet Archivé 1",
        description="Projet archivé 1",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=True,
    )
    project2 = Project(
        nom="Projet Archivé 2",
        description="Projet archivé 2",
        debut=date.today(),
        fin=date.today() + timedelta(days=60),
        archived=True,
    )
    # Créer un projet actif (archived == False)
    project3 = Project(
        nom="Projet Actif",
        description="Projet actif",
        debut=date.today(),
        fin=date.today() + timedelta(days=45),
        archived=False,
    )
    db_session.add_all([project1, project2, project3])
    db_session.commit()
    return [project1, project2], [project3]


def test_get_archived_projects_success(client, db_session, archived_projects_setup):
    """
    Vérifie que l'endpoint renvoie uniquement les projets archivés.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param archived_projects_setup: Tuple contenant (liste de projets archivés, liste de projets actifs).
    :rtype: None
    """
    archived, active = archived_projects_setup

    response = client.get("/api/v1/projet/archived")
    assert response.status_code == 200
    data = response.json()
    assert "archived_projects" in data
    # La liste retournée doit contenir uniquement les projets archivés
    assert len(data["archived_projects"]) == len(archived)
    for proj in data["archived_projects"]:
        assert proj["archived"] is True


def test_get_archived_projects_empty(client, db_session):
    """
    Vérifie que l'endpoint renvoie une liste vide lorsqu'il n'existe aucun projet archivé.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :rtype: None
    """
    # Supprimer tous les projets archivés
    db_session.query(Project).filter(Project.archived == True).delete()  # noqa: E712
    db_session.commit()

    response = client.get("/api/v1/projet/archived")
    assert response.status_code == 200
    data = response.json()
    assert "archived_projects" in data
    # La liste retournée doit être vide
    assert len(data["archived_projects"]) == 0
