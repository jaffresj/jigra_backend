"""
Modèle Message - Messages échangés dans un projet.

Chaque message est envoyé par un utilisateur et appartient à un projet.
"""

import uuid

from app.models.message_state import MessageStateEnum
from sqlalchemy import Column, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy import Enum
from app.database.config import Base


class Message(Base):
    """
    Modèle SQLAlchemy pour représenter un message dans un projet.

    Ce modèle définit la structure d'un message échangé dans le cadre d'un projet.
    Chaque message est associé à un utilisateur et à un projet spécifique.

    :param id: Identifiant unique du message.
    :type id: UUID
    :param content: Contenu textuel du message.
    :type content: str
    :param project_fk: Référence au projet auquel le message appartient.
    :type project_fk: int
    :param user_fk: Référence à l'utilisateur ayant envoyé le message.
    :type user_fk: int
    :param message_state_fk: Référence à l'état actuel du message.
    :type message_state_fk: int
    """

    __tablename__ = "message"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content = Column(Text, nullable=False)
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"))
    message_state_fk = Column(
        Enum(MessageStateEnum),
        ForeignKey("message_state.state", ondelete="SET NULL"),
        nullable=False,
        default=MessageStateEnum.NON_LU,
    )
