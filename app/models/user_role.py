"""
Modèle User_Role - Association entre User et Role.

Permet d'affecter un rôle spécifique à un utilisateur.
"""

from sqlalchemy import Column, Integer, ForeignKey, String
from app.database.config import Base


class UserRole(Base):
    """
    Modèle SQLAlchemy pour représenter l'association entre un utilisateur et un rôle.

    Attributes:
        role_fk (str): Nom du rôle associé.
        user_fk (int): Identifiant de l'utilisateur associé.
    """

    __tablename__ = "user_role"

    role_fk = Column(String(255), ForeignKey("role.nom", ondelete="CASCADE"), primary_key=True)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), primary_key=True)
