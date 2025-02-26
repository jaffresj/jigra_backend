"""
Module de gestion des notifications.

Ce module définit les routes pour récupérer et mettre à jour les préférences
de notification d'un utilisateur pour un projet donné.
"""

from app.models.user import User
from app.utils.security import current_user
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.notification_preference import NotificationPreference
from app.schemas.notification_preference import (
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
)

notifications_router = APIRouter(prefix="/notifications", tags=["notifications"])


@notifications_router.get(
    "/{project_id}/user/", response_model=NotificationPreferenceResponse
)
def get_notification_preferences(project_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère les préférences de notification pour un utilisateur donné sur un projet.

    :param project_id: Identifiant du projet.
    :type project_id: int
    :param user_id: Identifiant de l'utilisateur.
    :type user_id: int
    :param db: Session de base de données.
    :type db: Session
    :return: Les préférences de notification associées.
    :rtype: NotificationPreferenceResponse
    :raises HTTPException: Si aucune préférence n'est trouvée pour l'utilisateur dans le projet.
    """

    user_id = user.id

    preference = (
        db.query(NotificationPreference)
        .filter(
            NotificationPreference.project_fk == project_id,
            NotificationPreference.user_fk == user_id,
        )
        .first()
    )
    if not preference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Notification preferences not found"
        )
    return preference


@notifications_router.put(
    "/{project_id}/user", response_model=NotificationPreferenceResponse
)
def update_notification_preferences(
    project_id: int,
    update_data: NotificationPreferenceUpdate,
    db: Session = Depends(get_db), 
    user: User = Depends(current_user)
):
    """
    Met à jour les préférences de notification pour un utilisateur sur un projet donné.

    :param project_id: Identifiant du projet.
    :type project_id: int
    :param user_id: Identifiant de l'utilisateur.
    :type user_id: int
    :param update_data: Données de mise à jour des préférences de notification.
    :type update_data: NotificationPreferenceUpdate
    :param db: Session de base de données.
    :type db: Session
    :return: Les préférences de notification mises à jour.
    :rtype: NotificationPreferenceResponse
    :raises HTTPException: Si aucune préférence n'est trouvée pour l'utilisateur dans le projet.
    """

    user_id = user.id

    preference = (
        db.query(NotificationPreference)
        .filter(
            NotificationPreference.project_fk == project_id,
            NotificationPreference.user_fk == user_id,
        )
        .first()
    )
    if not preference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Notification preferences not found"
        )

    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(preference, key, value)
    db.commit()
    db.refresh(preference)
    return preference
