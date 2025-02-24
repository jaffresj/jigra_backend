"""
Modèle Message_State - Définition des états possibles d’un message.
Un message peut être "non lu", "lu", "supprimé", etc.
"""

from sqlalchemy import Column, Enum, event
import enum
from app.database.config import Base


class MessageStateEnum(str, enum.Enum):
    """
    Énumération des états possibles d'un message.

    :param NON_LU: État indiquant que le message n'a pas été lu.
    :param LU: État indiquant que le message a été lu.
    :param SUPPRIME: État indiquant que le message a été supprimé.
    """

    NON_LU = "Non lu"
    LU = "Lu"
    SUPPRIME = "Supprimé"


class MessageState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états d'un message.
    Chaque état correspond à un record dans la table 'message_state'.
    """

    __tablename__ = "message_state"

    # La colonne stocke l'enum
    state = Column(Enum(MessageStateEnum), primary_key=True)


@event.listens_for(MessageState.__table__, "after_create")
def insert_default_message_states(target, connection, **kw):
    """
    Lorsque la table message_state est créée, on insère les 3 valeurs par défaut.
    """
    connection.execute(
        target.insert(),
        [
            {"state": MessageStateEnum.NON_LU},
            {"state": MessageStateEnum.LU},
            {"state": MessageStateEnum.SUPPRIME},
        ],
    )
