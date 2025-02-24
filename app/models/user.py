"""
Modèle User - Stocke les informations des utilisateurs.

L'utilisateur est identifié par son email et possède un mot de passe sécurisé.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.config import Base
from app.models.project_members import project_members


class User(Base):
    """
    Modèle SQLAlchemy pour représenter un utilisateur.

    Ce modèle stocke les informations des utilisateurs, chacun étant identifié par une adresse email unique.
    Il inclut également des relations avec les projets, rôles et associations d'administration de projet.

    :param id: Identifiant unique de l'utilisateur.
    :type id: int
    :param nom: Nom de l'utilisateur.
    :type nom: str
    :param prenom: Prénom de l'utilisateur.
    :type prenom: str
    :param mail: Adresse email unique de l'utilisateur.
    :type mail: str
    :param mot_de_passe: Mot de passe haché de l'utilisateur.
    :type mot_de_passe: str
    """

    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)

    nom = Column(String(255), nullable=True)
    prenom = Column(String(255), nullable=True)
    mail = Column(String(255), unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)
    projects = relationship("Project", secondary=project_members, back_populates="users")

    roles = relationship("Role", secondary="user_role", back_populates="users")

    project_admin_associations = relationship("ProjectAdmin", back_populates="user_ref")

    notification_preferences = relationship(
        "NotificationPreference", back_populates="user", cascade="all, delete"
    )
