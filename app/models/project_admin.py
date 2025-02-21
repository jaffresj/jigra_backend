from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.database.config import Base


class ProjectAdmin(Base):
    """
    Modèle SQLAlchemy pour gérer les administrateurs des projets.

    Ce modèle représente la relation entre un projet et ses administrateurs.
    Chaque enregistrement associe un utilisateur à un projet, indiquant que cet utilisateur est un administrateur
     du projet.

    :param project_fk: Identifiant du projet.
    :type project_fk: int
    :param user_fk: Identifiant de l'utilisateur.
    :type user_fk: int
    """

    __tablename__ = "project_admin"

    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), primary_key=True)

    project_ref = relationship("Project", back_populates="admin_associations")
    user_ref = relationship("User", back_populates="project_admin_associations")
