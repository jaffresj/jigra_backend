"""
Modèle Timeline_Item - Représente un événement dans le projet.

Chaque événement est lié à un projet et peut avoir un type spécifique.
"""

from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from app.database.config import Base


class TimelineItem(Base):
    """
    Modèle SQLAlchemy pour représenter un élément de la timeline d’un projet.

    Attributes:
        id (int): Identifiant unique de l'élément.
        nom (str): Nom de l'événement.
        date (date): Date de l'événement.
        description (str): Description de l'événement.
        project_fk (int): Référence au projet associé.
        timeline_item_type_fk (int): Référence au type d'élément de la timeline.
    """

    __tablename__ = "timeline_item"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    timeline_item_type_fk = Column(Integer, ForeignKey("timeline_item_type.id", ondelete="SET NULL"))
