"""
Module définissant le modèle Exemple pour SQLAlchemy.

Ce module contient la définition du modèle SQLAlchemy pour stocker des exemples
dans la base de données.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.database.config import Base


class Exemple(Base):
    """
    Modèle SQLAlchemy pour stocker des exemples.

    :ivar int id: Identifiant unique de l'exemple.
    :ivar str nom: Nom de l'exemple (max 100 caractères).
    :ivar str description: Description détaillée de l'exemple (optionnelle).
    :ivar datetime date_creation: Date de création automatique de l'exemple.
    """

    __tablename__ = "exemples"

    id = Column(Integer, primary_key=True, index=True, doc="Identifiant unique de l'exemple")
    nom = Column(String(100), nullable=False, doc="Nom de l'exemple (max 100 caractères)")
    description = Column(
        Text, nullable=True, doc="Description détaillée de l'exemple (optionnelle)"
    )
    date_creation = Column(DateTime, server_default=func.now(), doc="Date de création automatique")
