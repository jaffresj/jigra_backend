"""
Modèle Notification - Gère les notifications envoyées aux utilisateurs.

Chaque notification est liée à un utilisateur et à un projet, et possède un état.
"""

from sqlalchemy import Column, Integer, Boolean, ForeignKey
from app.database.config import Base


class Notification(Base):
    """
    Modèle SQLAlchemy pour représenter une notification.

    Attributes:
        id (int): Identifiant unique de la notification.
        enabled (bool): Indique si la notification est activée.
        user_fk (int): Référence à l'utilisateur concerné.
        project_fk (int): Référence au projet concerné.
        ntf_state_fk (str): État de la notification (ex: "Non lue", "Lue").
    """

    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, index=True)
    enabled = Column(Boolean, default=True, nullable=False)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"))
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    ntf_state_fk = Column(Integer, ForeignKey("notification_state.type", ondelete="SET NULL"))
