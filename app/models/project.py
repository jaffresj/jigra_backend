"""
Modèle Project - Représente un projet.

Chaque projet possède un nom, une description et des dates de début et de fin.
"""

from sqlalchemy import Column, Integer, String, Text, Date, Boolean
from sqlalchemy.orm import relationship

from app.database.config import Base
from app.models.project_members import project_members


class Project(Base):
    """
    Modèle SQLAlchemy pour représenter un projet.

    Ce modèle définit la structure d'un projet, incluant ses attributs principaux tels que le nom, la description,
    les dates de début et de fin, ainsi que les relations avec d'autres entités comme les utilisateurs, les éléments
    de la timeline, et les états du projet.

    :param id: Identifiant unique du projet.
    :type id: int
    :param nom: Nom du projet.
    :type nom: str
    :param description: Description du projet.
    :type description: str
    :param debut: Date de début du projet.
    :type debut: date
    :param fin: Date de fin prévue du projet.
    :type fin: date
    :param archived: Indique si le projet est archivé.
    :type archived: bool
    """

    __tablename__ = "project"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    debut = Column(Date, nullable=True)
    fin = Column(Date, nullable=True)
    archived = Column(Boolean, nullable=True, default=False)

    timeline_items = relationship("TimelineItem", back_populates="project")

    users = relationship("User", secondary=project_members, back_populates="projects")

    admin_associations = relationship("ProjectAdmin", back_populates="project_ref")

    state_association = relationship(
        "ProjectStateAssociation", uselist=False, back_populates="project"
    )

    @property
    def state(self):
        return self.state_association.state.state if self.state_association else None
