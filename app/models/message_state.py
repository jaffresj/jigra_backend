"""
Modèle Message_State - Définition des états possibles d’un message.

Un message peut être "non lu", "lu", "supprimé", etc.
"""

from sqlalchemy import Column, String, Enum, event

import enum
from app.database.config import Base

class MessageStateEnum(str, enum.Enum):
    """
    Énumération des états possibles d'un message.

    Cette énumération définit les différents états qu'un message peut avoir, garantissant ainsi la cohérence

    :param NON_LU: État indiquant que le message n'a pas été lu.
    :type NON_LU: str
    :param LU: État indiquant que le message a été lu.
    :type LU: str
    :param SUPPRIME: État indiquant que le message a été supprimé.
    :type SUPPRIME: str
    """

    NON_LU = "Non lu"
    LU = "Lu"
    SUPPRIME = "Supprimé"

class MessageState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états d'un message.

    Ce modèle représente les états possibles qu'un message peut avoir, tels que "non lu", "lu", "supprimé", etc.

    :param nom: Nom de l'état du message.
    :type nom: str
    """

    __tablename__ = "message_state"

    state = Column(Enum(MessageStateEnum), primary_key=True)

@event.listens_for(MessageState.__table__, "after_create")
def insert_default_message_states(target, connection, **kw):
    # La table MessageState vient juste d'être créée
    # On insère les états par défaut
    connection.execute(
        target.insert(),
        [
            {"state": MessageStateEnum.NON_LU},
            {"state": MessageStateEnum.LU},
            {"state": MessageStateEnum.SUPPRIME},
        ],
    )