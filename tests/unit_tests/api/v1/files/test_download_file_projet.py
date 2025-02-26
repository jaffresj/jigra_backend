"""
Module de tests unitaires pour la route de téléchargement de fichiers.

Ce module contient des tests unitaires permettant de vérifier que la route de téléchargement de fichiers
fonctionne correctement en respectant les règles de gestion.

## Fonctionnalités testées :
- ✅ Téléchargement réussi d'un fichier pour un projet existant.
- ❌ Téléchargement d'un fichier pour un projet inexistant.
- ❌ Téléchargement d'un fichier inexistant pour un projet existant.

## Fixtures :
- `client` : Client de test pour FastAPI.
- `db_session` : Session SQLAlchemy de test.

## Tests :
- `test_download_file_success` : Vérifie le téléchargement réussi d'un fichier pour un projet existant.
- `test_download_file_no_project` : Vérifie le téléchargement d'un fichier pour un projet inexistant.
- `test_download_file_not_found` : Vérifie le téléchargement d'un fichier inexistant pour un projet existant.
"""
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

def test_download_file_success(client: TestClient, db_session):
    """
    Teste le téléchargement réussi d'un fichier pour un projet existant.
    """
    # 1) Créer un projet en base
    project = Project(nom="ProjetDownload", description="Test Download")
    db_session.add(project)
    db_session.commit()

    # 2) Préparer le fichier sur disque
    uploads_dir = "uploads"
    auteur = "Bob"
    nom_etape = "Etape1"
    nom_fichier = "document.txt"
    file_content = b"Hello from download test"
    file_dir = os.path.join(uploads_dir, str(project.id), auteur, nom_etape)
    os.makedirs(file_dir, exist_ok=True)
    file_path = os.path.join(file_dir, nom_fichier)
    with open(file_path, "wb") as f:
        f.write(file_content)

    # 3) Appeler la route de téléchargement
    url = f"/api/v1/projet/{project.id}/files/{auteur}/{nom_etape}/{nom_fichier}"
    response = client.get(url)

    # 4) Vérifier que le statut est 200 et le contenu correspond
    assert response.status_code == 200
    assert response.content == file_content
    # On vérifie que le header "content-disposition" contient le nom du fichier encadré de guillemets
    assert f'filename="{nom_fichier}"' in response.headers.get("content-disposition", "")

def test_download_file_no_project(client: TestClient, db_session):
    """
    Teste le téléchargement d'un fichier pour un projet inexistant.
    """
    url = "/api/v1/projet/999999/files/Alice/Etape2/file.txt"
    response = client.get(url)
    assert response.status_code == 404
    assert response.json()["detail"] == "Projet inexistant"

def test_download_file_not_found(client: TestClient, db_session):
    """
    Teste le téléchargement d'un fichier inexistant pour un projet existant.
    """
    # 1) Créer un projet en base
    project = Project(nom="ProjetDownloadNotFound", description="Test Download File Not Found")
    db_session.add(project)
    db_session.commit()

    # 2) Définir les paramètres sans créer le fichier
    auteur = "Alice"
    nom_etape = "Etape1"
    nom_fichier = "nonexistent.txt"

    # 3) Appeler la route de téléchargement
    url = f"/api/v1/projet/{project.id}/files/{auteur}/{nom_etape}/{nom_fichier}"
    response = client.get(url)
    assert response.status_code == 404
    assert response.json()["detail"] == "Fichier introuvable"
