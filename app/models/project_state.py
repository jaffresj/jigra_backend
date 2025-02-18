"""
Modèle Project_State - Définit les états d’un projet.

Exemples d’états : "En cours", "Terminé", "Annulé".
"""

from sqlalchemy import Column, String
from app.database.config import Base


class ProjectState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états possibles d’un projet.

    Attributes:
        state (str): Nom de l'état (ex: "En cours", "Terminé").
    """

    __tablename__ = "project_state"

    state = Column(String(255), primary_key=True)
    
    __table_args__ = ({"check": "state IN ('En cours', 'Terminé', 'Annulé')"})
