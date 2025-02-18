"""
Modèle Message - Messages échangés dans un projet.

Chaque message est envoyé par un utilisateur et appartient à un projet.
"""

import uuid
from sqlalchemy import Column, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.database.config import Base


class Message(Base):
    """
    Modèle SQLAlchemy pour représenter un message dans un projet.

    Attributes:
        id (UUID): Identifiant unique du message.
        content (str): Contenu du message.
        project_fk (int): Référence au projet concerné.
        user_fk (int): Référence à l'utilisateur ayant envoyé le message.
        message_state_fk (int): Référence à l'état du message.
    """

    __tablename__ = "message"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content = Column(Text, nullable=False)
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"))
    message_state_fk = Column(Integer, ForeignKey("message_state.nom", ondelete="SET NULL"))
