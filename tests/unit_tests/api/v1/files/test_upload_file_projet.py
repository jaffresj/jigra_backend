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


def test_upload_file_success(client: TestClient, db_session):
    """
    Teste l'upload réussi d'un fichier pour un projet existant.
    """
    # 1) Crée un projet
    project = Project(nom="ProjetUpload", description="Test Upload")
    db_session.add(project)
    db_session.commit()

    # 2) Simule l'upload d'un fichier
    file_content = b"Hello from test"
    url = f"/api/v1/projet/{project.id}/files/Bob/Etape1/document.txt/"
    response = client.post(
        url,
        files={"file": ("document.txt", file_content, "text/plain")},
    )

    # 3) Vérifie la réponse
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Fichier déposé avec succès"
    assert data["project_id"] == project.id
    assert data["auteur"] == "Bob"
    assert data["nom_etape"] == "Etape1"
    assert data["nom_fichier"] == "document.txt"

    # 4) Vérifie que le fichier a bien été créé sur le disque
    expected_path = os.path.join("uploads", str(project.id), "Bob", "Etape1", "document.txt")
    assert os.path.isfile(expected_path)


def test_upload_file_no_project(client: TestClient, db_session):
    """
    Teste l'upload d'un fichier pour un projet qui n'existe pas.
    """
    file_content = b"Some data"
    url = "/api/v1/projet/999999/files/Alice/Etape2/file.txt/"
    response = client.post(
        url,
        files={"file": ("file.txt", file_content, "text/plain")},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Projet inexistant"
