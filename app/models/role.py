"""
Modèle RoleEnum - Définit les rôles possibles d’un projet.

Exemples de rôles : "Chercheur", "Partenaire industriel".
"""

import enum

from sqlalchemy import Column, Enum, Text, event
from sqlalchemy.orm import relationship

from app.database.config import Base


class RoleEnum(str, enum.Enum):
    """
    Énumération des rôles possibles dans un projet.

    Cette énumération définit les différents rôles qu'un utilisateur peut avoir au sein d'un projet,
    garantissant ainsi la cohérence des valeurs utilisées pour représenter les rôles.

    :param CHERCHEUR: Rôle de chercheur.
    :type CHERCHEUR: str
    :param PARTENAIRE_INDUSTRIEL: Rôle de partenaire industriel.
    :type PARTENAIRE_INDUSTRIEL: str
    """

    CHERCHEUR = "Chercheur"
    PARTENAIRE_INDUSTRIEL = "Partenaire industriel"


class Role(Base):
    """
    Modèle SQLAlchemy pour définir les rôles et leurs permissions.

    Ce modèle représente les différents rôles au sein d'un projet, chacun associé à une liste de
    permissions spécifiques.
    Il permet de gérer les autorisations des utilisateurs en fonction de leur rôle.

    :param nom: Nom du rôle, défini par l'énumération RoleEnum.
    :type nom: RoleEnum
    :param permission: Liste des permissions associées au rôle, sous forme de texte.
    :type permission: str
    """

    __tablename__ = "role"

    nom = Column(Enum(RoleEnum), primary_key=True)
    permission = Column(Text, nullable=True)

    users = relationship("User", secondary="user_role", back_populates="roles")


@event.listens_for(Role.__table__, "after_create")
def insert_default_roles(target, connection, **kw):
    # La table Role vient juste d'être créée
    # On insère les rôles par défaut
    connection.execute(
        target.insert(),
        [
            {"nom": RoleEnum.CHERCHEUR, "permission": None},
            {"nom": RoleEnum.PARTENAIRE_INDUSTRIEL, "permission": None},
        ],
    )
