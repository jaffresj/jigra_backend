"""
Modèle Role - Définit les rôles et permissions.

Les rôles sont attribués aux utilisateurs et permettent de gérer les accès.
"""

from sqlalchemy import Column, String, Text
from app.database.config import Base


class Role(Base):
    """
    Modèle SQLAlchemy pour définir les rôles et leurs permissions.

    Attributes:
        nom (str): Nom du rôle (ex: chercheur, partenaire industriel).
        permission (str): Liste des permissions associées au rôle.
    """

    __tablename__ = "role"

    nom = Column(String(255), primary_key=True)
    permission = Column(Text, nullable=True)

    __table_args__ = ({"check": "nom IN ('chercheur', 'partenaire industriel')"})
