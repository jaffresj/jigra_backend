"""
Modèle Notification_State - Définition des états possibles d'une notification.

Exemples : "Non lue", "Lue", "Archivée".
"""

from sqlalchemy import Column, String
from app.database.config import Base


class NotificationState(Base):
    """
    Modèle SQLAlchemy pour représenter l'état d'une notification.

    Attributes:
        type (str): Type de notification (ex: "Non lue", "Lue").
    """

    __tablename__ = "notification_state"

    type = Column(String(255), primary_key=True)
