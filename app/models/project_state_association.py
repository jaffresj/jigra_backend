"""
Modèle Project_State_Association - Association entre un projet et son état.

Permet de suivre l'évolution des états d'un projet.
"""

from sqlalchemy import Column, Integer, ForeignKey
from app.database.config import Base


class ProjectStateAssociation(Base):
    """
    Modèle SQLAlchemy pour représenter l'association entre un projet et son état.

    Attributes:
        project_fk (int): Identifiant du projet.
        state_fk (str): Nom de l'état associé au projet.
    """

    __tablename__ = "project_state_association"

    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True)
    state_fk = Column(Integer, ForeignKey("project_state.state", ondelete="SET NULL"), primary_key=True)
