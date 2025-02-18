"""
Modèle Message_State - Définition des états possibles d’un message.

Un message peut être "non lu", "lu", "supprimé", etc.
"""

from sqlalchemy import Column, String
from app.database.config import Base


class MessageState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états d'un message.

    Attributes:
        nom (str): Nom de l'état du message (ex: "Non lu", "Lu").
    """

    __tablename__ = "message_state"

    nom = Column(String(255), primary_key=True)
