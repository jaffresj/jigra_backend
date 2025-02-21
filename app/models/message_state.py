"""
Modèle Message_State - Définition des états possibles d’un message.

Un message peut être "non lu", "lu", "supprimé", etc.
"""

from sqlalchemy import Column, String

from app.database.config import Base


class MessageState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états d'un message.

    Ce modèle représente les états possibles qu'un message peut avoir, tels que "non lu", "lu", "supprimé", etc.

    :param nom: Nom de l'état du message.
    :type nom: str
    """

    __tablename__ = "message_state"

    nom = Column(String(255), primary_key=True)
