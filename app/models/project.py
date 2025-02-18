"""
Modèle Project - Représente un projet.

Chaque projet possède un nom, une description et des dates de début et de fin.
"""

from sqlalchemy import Column, Integer, String, Text, Date
from app.database.config import Base


class Project(Base):
    """
    Modèle SQLAlchemy pour représenter un projet.

    Attributes:
        id (int): Identifiant unique du projet.
        nom (str): Nom du projet.
        description (str): Description du projet.
        debut (date): Date de début du projet.
        fin (date): Date de fin prévue du projet.
    """

    __tablename__ = "project"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    debut = Column(Date, nullable=True)
    fin = Column(Date, nullable=True)
