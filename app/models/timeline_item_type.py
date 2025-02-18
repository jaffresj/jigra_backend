"""
Modèle Timeline_Item_Type - Définit les types d’événements dans un projet.

Exemples : "Réunion", "Livrable", "Deadline".
"""

from sqlalchemy import Column, Integer, String
from app.database.config import Base


class TimelineItemType(Base):
    """
    Modèle SQLAlchemy pour représenter un type d’élément dans la timeline.

    Attributes:
        id (int): Identifiant unique du type d’événement.
        nom (str): Nom du type (ex: "Réunion", "Livrable").
    """

    __tablename__ = "timeline_item_type"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
