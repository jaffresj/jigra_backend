# tests/test_get_projects_for_a_user.py

"""
Module de tests pour la récupération des projets d'un utilisateur.

Ce module contient des tests unitaires permettant de vérifier que la route
`GET /projet/get_projects_for_a_user` retourne correctement la liste des projets
auxquels l'utilisateur connecté appartient, en précisant s'il est administrateur ou non.

## 🔹 Fonctionnalités testées :
- ✅ L'utilisateur reçoit la liste des projets auxquels il est associé.
- ✅ La réponse indique correctement si l'utilisateur est administrateur (`is_admin=True`).
- ❌ L'utilisateur ne reçoit rien s'il n'est dans **aucun projet** (liste vide `[]`).

## 🔹 Fixtures utilisées :
- `client` : Client de test FastAPI permettant d'interagir avec l'API.
- `db_session` : Session SQLAlchemy de test connectée à une base temporaire.
- `override_current_user` : Simule un utilisateur connecté avec l'ID `1` (dummy user).

## 🔹 Tests :
- `test_get_projects_for_a_user_with_projects`
  ➜ Vérifie que la route retourne **correctement** les projets d'un utilisateur
    et indique **s'il est administrateur ou non**.

- `test_get_projects_for_a_user_no_projects`
  ➜ Vérifie que la route retourne **une liste vide** lorsque l'utilisateur
    n'est **membre d'aucun projet**.
"""

from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.user import User


def test_get_projects_for_a_user_with_projects(client: TestClient, db_session: Session):
    """
    Vérifie que la route retourne bien la liste des projets avec le statut admin pour l'utilisateur.

    ## Scénario :
    1️⃣ Récupère l'utilisateur dummy (créé par l'override de `current_user` dans les fixtures).
    2️⃣ Crée deux projets `Project1` et `Project2`.
    3️⃣ Associe `Project1` et `Project2` à l'utilisateur.
    4️⃣ Ajoute une association `ProjectAdmin` uniquement pour `Project2` (l'utilisateur est admin).
    5️⃣ Appelle la route `GET /projet/get_projects_for_a_user`.
    6️⃣ Vérifie que la réponse contient bien deux projets :
        - `"Project1"` avec `"is_admin": False`
        - `"Project2"` avec `"is_admin": True`

    ## Attendus :
    - Code HTTP `200 OK`
    - Une liste contenant exactement 2 projets
    - La clé `"is_admin"` est correcte pour chaque projet
    """

    # 1️⃣ Récupérer l'utilisateur dummy (ID=1)
    dummy_user = db_session.query(User).filter(User.id == 1).first()
    assert dummy_user is not None

    # 2️⃣ Créer deux projets avec des objets date pour debut et fin
    project1 = Project(
        nom="Project1",
        description="Premier projet",
        archived=False,
        debut=date(2021, 1, 1),
        fin=date(2021, 1, 31)
    )
    project2 = Project(
        nom="Project2",
        description="Second projet",
        archived=False,
        debut=date(2021, 2, 1),
        fin=date(2021, 2, 28)
    )
    db_session.add_all([project1, project2])
    db_session.commit()
    db_session.refresh(project1)
    db_session.refresh(project2)

    # 3️⃣ Associer les projets à l'utilisateur
    dummy_user.projects.append(project1)
    dummy_user.projects.append(project2)
    db_session.commit()

    dummy_user_id = getattr(dummy_user, "id")

    # 4️⃣ Ajouter l'utilisateur comme administrateur uniquement sur `Project2`
    admin_assoc = ProjectAdmin(project_fk=project2.id, user_fk=dummy_user_id)
    db_session.add(admin_assoc)
    db_session.commit()

    # 5️⃣ Appeler la route `GET /projet/get_projects_for_a_user`
    response = client.get("/api/v1/projet/get_projects_for_a_user")
    assert response.status_code == 200

    # 6️⃣ Vérifier le contenu de la réponse
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2

    # Convertir en dictionnaire {nom_projet: is_admin} pour faciliter la validation
    projects_dict = {item["project_name"]: item["is_admin"] for item in data}

    assert projects_dict.get("Project1") is False  # Pas admin
    assert projects_dict.get("Project2") is True   # Admin


def test_get_projects_for_a_user_no_projects(client: TestClient, db_session: Session):
    """
    Vérifie que la route retourne une liste vide lorsque l'utilisateur n'est associé à aucun projet.

    ## Scénario :
    1️⃣ Récupère l'utilisateur dummy (créé par `override_current_user`).
    2️⃣ S'assure qu'il n'a **aucun projet** dans `user.projects`.
    3️⃣ Vérifie aussi qu'il n'a **aucune association** en tant qu'`admin` (`ProjectAdmin`).
    4️⃣ Appelle la route `GET /projet/get_projects_for_a_user`.
    5️⃣ Vérifie que la réponse est une liste vide `[]`.

    ## Attendus :
    - Code HTTP `200 OK`
    - Une liste vide (`[]`)
    """

    # 1️⃣ Récupérer l'utilisateur dummy (ID=1)
    dummy_user = db_session.query(User).filter(User.id == 1).first()
    assert dummy_user is not None

    # 2️⃣ S'assurer que l'utilisateur n'a **aucun projet**
    dummy_user.projects = []

    # 3️⃣ Supprimer toutes les associations admin `ProjectAdmin` (s'il y en a)
    db_session.query(ProjectAdmin).filter(ProjectAdmin.user_fk == dummy_user.id).delete()
    db_session.commit()

    # 4️⃣ Appeler la route `GET /projet/get_projects_for_a_user`
    response = client.get("/api/v1/projet/get_projects_for_a_user")
    assert response.status_code == 200

    # 5️⃣ Vérifier que la réponse est une liste vide
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0  # Aucun projet retourné
