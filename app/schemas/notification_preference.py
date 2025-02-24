"""
Module de gestion des schémas Pydantic pour les préférences de notification.

Ce module définit les schémas Pydantic utilisés pour la validation et la
sérialisation des données liées aux préférences de notification des utilisateurs.
Les schémas incluent des modèles pour la création, la mise à jour et la réponse
des préférences de notification, facilitant ainsi l'intégration avec les API
et les bases de données.

Classes :
- NotificationPreferenceBase: Schéma de base pour les préférences de notification.
- NotificationPreferenceCreate: Schéma pour la création de nouvelles préférences de notification.
- NotificationPreferenceUpdate: Schéma pour la mise à jour des préférences de notification existantes.
- NotificationPreferenceResponse: Schéma pour les réponses des préférences de notification, incluant l'ID.

Utilisation :
- Ces schémas sont utilisés pour valider les données entrantes et sortantes
  dans les API, garantissant que les préférences de notification sont correctement
  structurées et conformes aux attentes de l'application.

Exemple d'utilisation :
    preference_create = NotificationPreferenceCreate(
        user_fk=1,
        project_fk=10,
        notify_message=True,
        notify_added=False,
        notify_removed=True,
        notify_promoted=True
    )
    preference_dict = preference_create.dict()
"""

from typing import Optional
from pydantic import BaseModel


class NotificationPreferenceBase(BaseModel):
    """
    Schéma de base pour les préférences de notification.

    Ce modèle définit les champs communs à toutes les opérations liées aux
    préférences de notification, avec des valeurs par défaut pour chaque type
    de notification.

    Attributes:
        notify_message (bool): Indique si l'utilisateur souhaite être notifié des nouveaux messages.
        notify_added (bool): Indique si l'utilisateur souhaite être notifié lorsqu'il est ajouté à un projet.
        notify_removed (bool): Indique si l'utilisateur souhaite être notifié lorsqu'il est retiré d'un projet.
        notify_promoted (bool): Indique si l'utilisateur souhaite être notifié lorsqu'il est promu administrateur.
    """

    notify_message: bool = True
    notify_added: bool = True
    notify_removed: bool = True
    notify_promoted: bool = True


class NotificationPreferenceCreate(NotificationPreferenceBase):
    """
    Schéma pour la création de nouvelles préférences de notification.

    Ce modèle étend `NotificationPreferenceBase` en ajoutant des champs
    nécessaires pour créer une nouvelle entrée de préférence de notification
    dans la base de données.

    Attributes:
        user_fk (int): Clé étrangère référençant l'utilisateur associé.
        project_fk (int): Clé étrangère référençant le projet associé.
    """

    user_fk: int
    project_fk: int


class NotificationPreferenceUpdate(BaseModel):
    """
    Schéma pour la mise à jour des préférences de notification existantes.

    Ce modèle permet de mettre à jour partiellement les préférences de
    notification, en spécifiant uniquement les champs à modifier.

    Attributes:
        notify_message (Optional[bool]): Indique si l'utilisateur souhaite être notifié des nouveaux messages.
        notify_added (Optional[bool]): Indique si l'utilisateur souhaite être notifié lorsqu'il est
         ajouté à un projet.
        notify_removed (Optional[bool]): Indique si l'utilisateur souhaite être notifié lorsqu'il est
         retiré d'un projet.
        notify_promoted (Optional[bool]): Indique si l'utilisateur souhaite être notifié lorsqu'il est
         promu administrateur.
    """

    notify_message: Optional[bool] = None
    notify_added: Optional[bool] = None
    notify_removed: Optional[bool] = None
    notify_promoted: Optional[bool] = None


class NotificationPreferenceResponse(NotificationPreferenceBase):
    """
    Schéma pour les réponses des préférences de notification.

    Ce modèle étend `NotificationPreferenceBase` en ajoutant des champs
    supplémentaires nécessaires pour les réponses API, incluant l'ID de
    l'entrée de préférence de notification.

    Attributes:
        id (int): Identifiant unique de la préférence de notification.
        user_fk (int): Clé étrangère référençant l'utilisateur associé.
        project_fk (int): Clé étrangère référençant le projet associé.
    """

    id: int
    user_fk: int
    project_fk: int

    class Config:
        orm_mode = True
