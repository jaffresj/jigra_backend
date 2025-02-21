"""
Modèle Project_State_Association - Association entre un projet et son état.

Permet de suivre l'évolution des états d'un projet.
"""

from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import relationship

from app.database.config import Base


class ProjectStateAssociation(Base):
    """
    Modèle SQLAlchemy pour représenter l'association entre un projet et son état.

    Ce modèle permet de suivre l'évolution des états d'un projet en associant chaque projet à un état spécifique.
    Il facilite la gestion et le suivi des changements d'état au fil du temps.

    :param project_fk: Identifiant du projet.
    :type project_fk: int
    :param state_fk: Nom de l'état associé au projet.
    :type state_fk: str
    """

    __tablename__ = "project_state_association"

    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True)
    state_fk = Column(
        String(255), ForeignKey("project_state.state", ondelete="SET NULL"), nullable=True
    )

    project = relationship("Project", back_populates="state_association")
    state = relationship("ProjectState")
