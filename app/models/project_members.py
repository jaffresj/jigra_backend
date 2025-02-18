"""
Modèle Project_Members - Association entre User et Project.

Permet d'affecter des utilisateurs à des projets.
"""

from sqlalchemy import Column, Integer, ForeignKey
from app.database.config import Base


class ProjectMembers(Base):
    """
    Modèle SQLAlchemy pour représenter l'association entre un projet et un utilisateur.

    Attributes:
        project_fk (int): Référence au projet.
        user_fk (int): Référence à l'utilisateur.
    """

    __tablename__ = "project_members"

    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), primary_key=True)
