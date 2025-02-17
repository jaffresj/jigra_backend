"""
Exemple API File
"""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.exemple import Exemple
from app.schemas.exemple import ExempleCreate, ExempleResponse

exemple_router = APIRouter(prefix="/exemple", tags=["exemple"])


@exemple_router.post("/", response_model=ExempleResponse)
def create_exemple(exemple: ExempleCreate, db: Session = Depends(get_db)):
    """
    Crée un nouvel exemple et l'enregistre dans la base de données.

    :param exemple: Données du nouvel exemple à créer.
    :type exemple: ExempleCreate
    :param db: Session SQLAlchemy injectée via Depends.
    :type db: Session
    :return: L'exemple créé avec son ID et sa date de création.
    :rtype: ExempleResponse
    """
    db_exemple = Exemple(nom=exemple.nom, description=exemple.description)
    db.add(db_exemple)
    db.commit()
    db.refresh(db_exemple)
    return db_exemple


@exemple_router.get("/", response_model=List[ExempleResponse])
def get_exemples(db: Session = Depends(get_db)):
    """
    Récupère tous les exemples enregistrés dans la base de données.

    :param db: Session SQLAlchemy injectée via Depends.
    :type db: Session
    :return: Liste des exemples disponibles.
    :rtype: List[ExempleResponse]
    """
    return db.query(Exemple).all()
