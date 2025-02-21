"""
Modèle Notification_State - Définition des états possibles d'une notification.

Exemples : "Non lue", "Lue", "Archivée".
"""

from sqlalchemy import Column, String

from app.database.config import Base


class NotificationState(Base):
    """
    Modèle SQLAlchemy pour représenter l'état d'une notification.

    Ce modèle définit les différents états possibles d'une notification, tels que "Non lue", "Lue", "Archivée", etc.
    Chaque état est représenté par un type unique.

    :param type: Type de l'état de la notification (ex: "Non lue", "Lue").
    :type type: str
    """

    __tablename__ = "notification_state"

    type = Column(String(255), primary_key=True)
