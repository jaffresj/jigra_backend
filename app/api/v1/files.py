"""
Module `files.py` de l'API FastAPI pour la gestion des fichiers d'un projet.

Ce module contient les routes et fonctions pour la gestion des fichiers d'un projet,
permettant de déposer, lister, télécharger et supprimer des fichiers dans le cadre d'un projet.

## **Fonctionnalités principales :** 
- Déposer un fichier dans un projet
- Lister les fichiers d'un projet
- Télécharger un fichier d'un projet
- Supprimer un fichier d'un projet
"""
import os
from app.models.user import User
from app.utils.security import current_user
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

# On importe la config
from app.utils.config import settings
from app.database.config import get_db
from app.models.project import Project

files_router = APIRouter(prefix="/projet/{project_id}/files", tags=["files"])

# Récupération du chemin d’upload depuis la config
UPLOAD_DIR = settings.UPLOAD_DIR


@files_router.get("/", response_model=dict)
async def list_project_files(
    project_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Lister les fichiers d'un projet.

    :param project_id: ID du projet
    :type project_id: int
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Liste des fichiers du projet.
    :rtype: dict
    :raises HTTPException: Projet inexistant
    """
    # Vérifier l'existence en base
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet inexistant")

    # Chemin du projet
    project_dir = os.path.join(UPLOAD_DIR, str(project_id))

    # Si le dossier du projet n'existe pas, on peut renvoyer 404
    if not os.path.isdir(project_dir):
        raise HTTPException(status_code=404, detail="Aucun dossier pour ce projet")

    # Parcourir récursivement les fichiers
    fichiers = []
    for root, dirs, files in os.walk(project_dir):
        for f in files:
            rel_path = os.path.relpath(os.path.join(root, f), project_dir)
            fichiers.append(rel_path)

    return {"project_id": project_id, "fichiers": fichiers}


@files_router.post("/{auteur}/{nom_etape}/{nom}/", response_model=dict)
async def upload_file_projet(
    project_id: int,
    auteur: str,
    nom_etape: str,
    nom: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Déposer un fichier dans un projet, pour un auteur et une étape donnés.

    :param project_id: ID du projet
    :type project_id: int
    :param auteur: Auteur du fichier
    :type auteur: str
    :param nom_etape: Nom de l'étape
    :type nom_etape: str
    :param nom: Nom du fichier
    :type nom: str
    :param file: Fichier à déposer
    :type file: UploadFile
    :param db: Session de base de données
    :type db: Session
    :param user: Utilisateur actuel
    :type user: User
    :return: Informations sur le fichier déposé
    :rtype: dict
    :raises HTTPException: Projet inexistant
    """
    # Vérifier l'existence du projet
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet inexistant")

    # Construire le chemin (uploads/<project_id>/<auteur>/<nom_etape>/<nom>)
    target_dir = os.path.join(UPLOAD_DIR, str(project_id), auteur, nom_etape)
    os.makedirs(target_dir, exist_ok=True)

    file_path = os.path.join(target_dir, nom)

    # Écriture du contenu
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    return {
        "message": "Fichier déposé avec succès",
        "project_id": project_id,
        "auteur": auteur,
        "nom_etape": nom_etape,
        "nom_fichier": nom,
        "path": file_path,
    }


@files_router.delete("/{auteur}/{nom_etape}/{nom}/", response_model=dict)
async def delete_file_projet(
    project_id: int,
    auteur: str,
    nom_etape: str,
    nom: str,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Supprimer un fichier d'un projet, pour un auteur et une étape donnés.

    :param project_id: ID du projet
    :type project_id: int
    :param auteur: Auteur du fichier
    :type auteur: str
    :param nom_etape: Nom de l'étape
    :type nom_etape: str
    :param nom: Nom du fichier
    :type nom: str
    :param db: Session de base de données
    :type db: Session
    :param user: Utilisateur actuel
    :type user: User
    :return: Informations sur le fichier supprimé
    :rtype: dict
    :raises HTTPException: Projet inexistant, Fichier introuvable
    """
    # Vérifier l'existence du projet
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet inexistant")

    file_path = os.path.join(UPLOAD_DIR, str(project_id), auteur, nom_etape, nom)

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Fichier introuvable")

    os.remove(file_path)
    return {
        "message": "Fichier supprimé",
        "project_id": project_id,
        "auteur": auteur,
        "nom_etape": nom_etape,
        "nom_fichier": nom,
    }


@files_router.get("/{auteur}/{nom_etape}/{nom}", response_model=dict)
async def download_file_projet(
    project_id: int,
    auteur: str,
    nom_etape: str,
    nom: str,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Télécharger un fichier d'un projet pour un auteur et une étape donnés.

    :param project_id: ID du projet
    :param auteur: Auteur du fichier
    :param nom_etape: Nom de l'étape
    :param nom: Nom du fichier
    :param db: Session de base de données
    :param user: Utilisateur actuel
    :return: Renvoie le fichier via FileResponse
    :raises HTTPException: Projet ou fichier introuvable
    """
    # Vérifier l'existence du projet
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet inexistant")
    
    # Construire le chemin complet du fichier
    file_path = os.path.join(UPLOAD_DIR, str(project_id), auteur, nom_etape, nom)
    
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Fichier introuvable")
    
    # Renvoie le fichier pour téléchargement
    return FileResponse(file_path, filename=nom)