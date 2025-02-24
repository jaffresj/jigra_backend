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


def test_delete_file_success(client: TestClient, db_session):
    """
    Teste la suppression réussie d'un fichier.
    """
    # 1) Crée un projet
    project = Project(nom="ProjetDelete", description="Suppression test")
    db_session.add(project)
    db_session.commit()

    # 2) Crée physiquement le fichier
    file_dir = os.path.join("uploads", str(project.id), "Carl", "Etape3")
    os.makedirs(file_dir, exist_ok=True)
    file_path = os.path.join(file_dir, "doc.pdf")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("Some content")

    # 3) Appelle la route DELETE
    url = f"/api/v1/projet/{project.id}/files/Carl/Etape3/doc.pdf/"
    response = client.delete(url)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Fichier supprimé"
    assert data["project_id"] == project.id
    assert data["auteur"] == "Carl"
    assert data["nom_etape"] == "Etape3"
    assert data["nom_fichier"] == "doc.pdf"

    # 4) Vérifie que le fichier n'existe plus
    assert not os.path.isfile(file_path), "Le fichier doit avoir été supprimé"


def test_delete_file_no_project(client: TestClient, db_session):
    """
    Teste la suppression dans un projet qui n'existe pas.
    """
    url = "/api/v1/projet/999999/files/John/Step1/fichier.txt/"
    response = client.delete(url)
    assert response.status_code == 404
    assert response.json()["detail"] == "Projet inexistant"


def test_delete_file_not_found(client: TestClient, db_session):
    """
    Teste la suppression d'un fichier inexistant dans un projet existant.
    """
    # 1) Crée un projet
    project = Project(nom="ProjetFichierManquant", description="Aucun fichier")
    db_session.add(project)
    db_session.commit()

    # 2) N'écrit pas le fichier => il n'existe pas physiquement
    url = f"/api/v1/projet/{project.id}/files/John/Step1/nonexistant.txt/"
    response = client.delete(url)
    assert response.status_code == 404
    assert response.json()["detail"] == "Fichier introuvable"
