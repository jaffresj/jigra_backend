"""
Modèle User_Role - Association entre User et Role.

Permet d'affecter un rôle spécifique à un utilisateur.
"""

from sqlalchemy import Column, Integer, ForeignKey, String

from app.database.config import Base


class UserRole(Base):
    """
    Modèle SQLAlchemy pour représenter l'association entre un utilisateur et un rôle.

    Ce modèle permet d'associer un rôle spécifique à un utilisateur, facilitant ainsi la gestion des permissions
    et des responsabilités au sein d'un projet. Chaque enregistrement lie un utilisateur à un rôle particulier.

    :param role_fk: Nom du rôle associé à l'utilisateur.
    :type role_fk: int
    :param user_fk: Identifiant de l'utilisateur associé au rôle.
    :type user_fk: int
    """

    __tablename__ = "user_role"

    role_fk = Column(String(255), ForeignKey("role.nom", ondelete="CASCADE"), primary_key=True)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), primary_key=True)
