"""
Module de gestion des préférences de notification des utilisateurs.

Ce module définit le modèle `NotificationPreference`, qui permet de gérer les
préférences de notification des utilisateurs pour des projets spécifiques.
Chaque utilisateur peut choisir de recevoir des notifications pour différents
événements liés à un projet, tels que l'ajout de messages, l'ajout ou le
retrait de l'utilisateur du projet, ou la promotion en tant qu'administrateur.

Classes :
- NotificationPreference: Représente les préférences de notification d'un
  utilisateur pour un projet donné.

Relations :
- La classe `NotificationPreference` est liée aux modèles `User` et `Project`
  via des clés étrangères, permettant de définir des relations bidirectionnelles
  entre les utilisateurs, les projets, et leurs préférences de notification.

Utilisation :
- Ce modèle est utilisé pour personnaliser les notifications envoyées aux
  utilisateurs en fonction de leurs préférences, améliorant ainsi l'expérience
  utilisateur en évitant les notifications non désirées.

Exemple d'utilisation :
    preference = NotificationPreference(
        user_fk=1,
        project_fk=10,
        notify_message=True,
        notify_added=False,
        notify_removed=True,
        notify_promoted=True
    )
    session.add(preference)
    session.commit()
"""

from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database.config import Base


class NotificationPreference(Base):
    """
    Permet à un utilisateur de définir, pour chaque projet, les notifications qu'il souhaite recevoir.

    Les préférences disponibles sont :
      - notify_message : pour être notifié lorsqu'un message est reçu.
      - notify_added : pour être notifié lorsqu'il est ajouté à un projet.
      - notify_removed : pour être notifié lorsqu'il est retiré d'un projet.
      - notify_promoted : pour être notifié lorsqu'il est promu administrateur.
    """

    __tablename__ = "notification_preference"

    id = Column(Integer, primary_key=True, index=True)
    user_fk = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    project_fk = Column(Integer, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)

    notify_message = Column(Boolean, default=True, nullable=False)
    notify_added = Column(Boolean, default=True, nullable=False)
    notify_removed = Column(Boolean, default=True, nullable=False)
    notify_promoted = Column(Boolean, default=True, nullable=False)

    # Relations
    user = relationship("User", back_populates="notification_preferences")
    project = relationship("Project", back_populates="notification_preferences")
