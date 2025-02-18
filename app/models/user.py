"""
Modèle User - Stocke les informations des utilisateurs.

L'utilisateur est identifié par son email et possède un mot de passe sécurisé.
"""

from sqlalchemy import Column, Integer, String
from app.database.config import Base


class User(Base):
    """
    Modèle SQLAlchemy pour représenter un utilisateur.

    Attributes:
        id (int): Identifiant unique de l'utilisateur.
        nom (str): Nom de l'utilisateur.
        prenom (str): Prénom de l'utilisateur.
        mail (str): Adresse email unique de l'utilisateur.
        mot_de_passe (str): Mot de passe haché de l'utilisateur.
    """

    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=True)
    prenom = Column(String(255), nullable=True)
    mail = Column(String(255), unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)