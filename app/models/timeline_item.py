"""
Modèle Timeline_Item - Représente un événement dans le projet.

Chaque événement est lié à un projet et peut avoir un type spécifique.
"""

from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.database.config import Base


class TimelineItem(Base):
    """
    Modèle SQLAlchemy pour représenter un élément de la timeline d’un projet.

    Ce modèle définit les événements ou étapes clés d'un projet, chacun étant associé à un projet spécifique
    et pouvant avoir un type particulier. Il permet de suivre l'évolution des activités au sein du projet.

    :param id: Identifiant unique de l'élément de la timeline.
    :type id: int
    :param nom: Nom de l'événement.
    :type nom: str
    :param date: Date à laquelle l'événement se produit.
    :type date: date
    :param description: Description détaillée de l'événement.
    :type description: str
    :param project_fk: Référence au projet auquel l'événement est associé.
    :type project_fk: int
    :param timeline_item_type_fk: Référence au type d'élément de la timeline.
    :type timeline_item_type_fk: int
    """

    __tablename__ = "timeline_item"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    timeline_item_type_fk = Column(
        Integer, ForeignKey("timeline_item_type.id", ondelete="SET NULL")
    )

    project = relationship("Project", back_populates="timeline_items")
    timeline_item_type = relationship("TimelineItemType", back_populates="timeline_items")
