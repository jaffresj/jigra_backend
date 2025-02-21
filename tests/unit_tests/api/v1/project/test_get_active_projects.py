# tests/unit_tests/api/v1/project/test_get_active_projects.py

"""
Module de tests pour la récupération des projets actifs.

Ce module contient des tests unitaires permettant de vérifier que l'endpoint
de récupération des projets actifs (`/api/v1/projet/active`) fonctionne correctement.

## Fonctionnalités testées :
- ✅ Récupération réussie des projets actifs.
- ✅ Vérification que seuls les projets non archivés sont renvoyés.
- ❌ Vérification du comportement lorsque la liste des projets actifs est vide.

## Fixtures :
- `active_projects` : Crée plusieurs projets (actifs et archivés) pour les tests.

## Tests :
- `test_get_active_projects_success` : Vérifie que seuls les projets actifs sont retournés.
- `test_get_active_projects_empty` : Vérifie que l'endpoint renvoie une liste vide si aucun projet actif n'existe.
"""

from datetime import date, timedelta

import pytest

from app.models.project import Project


@pytest.fixture
def active_projects(db_session):
    """
    Crée plusieurs projets actifs et archivés pour tester l'endpoint
    de récupération des projets actifs.

    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :return: Tuple contenant (liste de projets actifs, liste de projets archivés).
    :rtype: tuple(list[Project], list[Project])
    """
    # Créer deux projets actifs (archived == False)
    project1 = Project(
        nom="Projet Actif 1",
        description="Projet actif 1",
        debut=date.today(),
        fin=date.today() + timedelta(days=30),
        archived=False,
    )
    project2 = Project(
        nom="Projet Actif 2",
        description="Projet actif 2",
        debut=date.today(),
        fin=date.today() + timedelta(days=60),
        archived=False,
    )
    # Créer un projet archivé (archived == True)
    project3 = Project(
        nom="Projet Archivé",
        description="Projet archivé",
        debut=date.today(),
        fin=date.today() + timedelta(days=45),
        archived=True,
    )
    db_session.add_all([project1, project2, project3])
    db_session.commit()
    return [project1, project2], [project3]


def test_get_active_projects_success(client, db_session, active_projects):
    """
    Vérifie que l'endpoint renvoie uniquement les projets actifs (non archivés).

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :type db_session: Session
    :param active_projects: Tuple contenant (liste de projets actifs, liste de projets archivés).
    :rtype: None
    """
    active, archived = active_projects

    response = client.get("/api/v1/projet/active")
    assert response.status_code == 200
    data = response.json()
    assert "active_projects" in data
    # Le nombre de projets actifs retourné doit correspondre à la liste active
    assert len(data["active_projects"]) == len(active)
    # Vérifier que chaque projet retourné a archived == False
    for proj in data["active_projects"]:
        assert proj["archived"] is False


def test_get_active_projects_empty(client, db_session):
    """
    Vérifie que l'endpoint renvoie une liste vide lorsqu'il n'y a aucun projet actif.

    :param client: Instance du client de test FastAPI.
    :type client: TestClient
    :param db_session: Session SQLAlchemy pour la base de données de test.
    :rtype: None
    """
    # Supprimer tous les projets existants
    db_session.query(Project).delete()
    db_session.commit()

    response = client.get("/api/v1/projet/active")
    assert response.status_code == 200
    data = response.json()
    assert "active_projects" in data
    # La liste retournée doit être vide
    assert len(data["active_projects"]) == 0
