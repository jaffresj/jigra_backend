"""
Modèle Notification - Gère les notifications envoyées aux utilisateurs.

Chaque notification est liée à un utilisateur et à un projet, et possède un état.
"""

from sqlalchemy import Column, Integer, Boolean, ForeignKey

from app.database.config import Base


class Notification(Base):
    """
    Modèle SQLAlchemy pour représenter une notification.

    Ce modèle gère les notifications envoyées aux utilisateurs dans le cadre d'un projet.
    Chaque notification est associée à un utilisateur et à un projet spécifique, et possède un état.

    :param id: Identifiant unique de la notification.
    :type id: int
    :param enabled: Indique si la notification est activée.
    :type enabled: bool
    :param user_fk: Référence à l'utilisateur concerné par la notification.
    :type user_fk: int
    :param project_fk: Référence au projet concerné par la notification.
    :type project_fk: int
    :param ntf_state_fk: État de la notification (ex: "Non lue", "Lue").
    :type ntf_state_fk: int
    """

    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, index=True)
    enabled = Column(Boolean, default=True, nullable=False)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"))
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"))
    ntf_state_fk = Column(Integer, ForeignKey("notification_state.type", ondelete="SET NULL"))
