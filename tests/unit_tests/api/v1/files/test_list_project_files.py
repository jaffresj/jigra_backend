import os
import shutil
from fastapi.testclient import TestClient
from app.models.project import Project


def setup_module(module):
    """
    Crée le dossier 'uploads' avant les tests du module,
    s'il n'existe pas déjà.
    """
    uploads_dir = "uploads"
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)


def teardown_module(module):
    """
    Supprime le dossier 'uploads' après les tests du module.
    """
    uploads_dir = "uploads"
    if os.path.exists(uploads_dir):
        shutil.rmtree(uploads_dir)


def test_list_project_files_success(client: TestClient, db_session):
    """
    Teste la récupération réussie de la liste de fichiers d'un projet existant.
    """
    # 1) Crée un projet en base
    project = Project(nom="ProjetTest", description="Un projet de test")
    db_session.add(project)
    db_session.commit()

    # 2) Crée un dossier local correspondant et un sous-dossier contenant un fichier
    project_dir = os.path.join("uploads", str(project.id))
    os.makedirs(project_dir, exist_ok=True)
    sub_dir = os.path.join(project_dir, "docs")
    os.makedirs(sub_dir, exist_ok=True)

    file_path = os.path.join(sub_dir, "testfile.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("Hello World")

    # 3) Appelle l'endpoint
    response = client.get(f"/api/v1/projet/{project.id}/files/")
    assert response.status_code == 200
    data = response.json()

    # 4) Vérifie le résultat
    assert data["project_id"] == project.id
    # Exemple de chemin relatif : "docs/testfile.txt"
    assert "docs/testfile.txt" in data["fichiers"]


def test_list_project_files_no_project(client: TestClient, db_session):
    """
    Teste l'appel de la route pour un projet qui n'existe pas en base.
    """
    response = client.get("/api/v1/projet/999999/files/")
    assert response.status_code == 404
    assert response.json()["detail"] == "Projet inexistant"


def test_list_project_files_folder_not_found(client: TestClient, db_session):
    """
    Teste la récupération des fichiers quand le dossier n'existe pas sur le disque,
    alors que le projet existe en base.
    """
    # 1) Crée un projet en base
    project = Project(nom="ProjetVide", description="Pas de dossier")
    db_session.add(project)
    db_session.commit()

    # 2) Supprime volontairement le dossier uploads/<project_id>/ s'il existe
    project_dir = os.path.join("uploads", str(project.id))
    if os.path.exists(project_dir):
        shutil.rmtree(project_dir)

    # 3) Appelle l'endpoint
    response = client.get(f"/api/v1/projet/{project.id}/files/")
    assert response.status_code == 404
    assert response.json()["detail"] == "Aucun dossier pour ce projet"
