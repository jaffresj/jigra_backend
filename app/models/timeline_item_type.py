"""
Modèle Timeline_Item_Type - Définit les types d’événements dans un projet.

Exemples : "Réunion", "Livrable", "Deadline".
"""

import enum

from sqlalchemy import Column, Enum, event, Integer, String
from sqlalchemy.orm import relationship

from app.database.config import Base

class TimelineItemTypeEnum(str, enum.Enum):
    """
    Énumération des types d’événements possibles dans un projet.

    Cette énumération définit les différents types d'événements qui peuvent être associés à un projet,

    :param REUNION: Type d'événement correspondant à une réunion.
    :type REUNION: str
    :param LIVRABLE: Type d'événement correspondant à un livrable.
    :type LIVRABLE: str
    :param DEADLINE: Type d'événement correspondant à une deadline.
    :type DEADLINE: str
    """

    REUNION = "Réunion"
    LIVRABLE = "Livrable"
    DEADLINE = "Deadline"

class TimelineItemType(Base):
    """
    Modèle SQLAlchemy pour représenter un type d’élément dans la timeline.

    Ce modèle définit les différents types d'événements qui peuvent être associés à un projet,
    tels que "Réunion", "Livrable", "Deadline", etc. Il permet de catégoriser les événements
    dans la timeline pour une meilleure organisation et gestion des activités.

    :param id: Identifiant unique du type d’événement.
    :type id: int
    :param nom: Nom du type d'événement (ex: "Réunion", "Livrable").
    :type nom: str
    """

    __tablename__ = "timeline_item_type"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)

    timeline_items = relationship("TimelineItem", back_populates="timeline_item_type")

@event.listens_for(TimelineItemType.__table__, "after_create")
def insert_default_types(target, connection, **kw):
    # La table TimelineItemType vient juste d'être créée
    # On insère les types par défaut
    connection.execute(
        target.insert(),
        [
            {"nom": TimelineItemTypeEnum.REUNION},
            {"nom": TimelineItemTypeEnum.LIVRABLE},
            {"nom": TimelineItemTypeEnum.DEADLINE},
        ],
    )
