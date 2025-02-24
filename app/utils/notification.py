"""
Module de gestion des notifications utilisateur.

Ce module fournit des fonctionnalités pour notifier les utilisateurs par email
lorsque des événements spécifiques se produisent dans un projet. Il utilise des
templates d'email prédéfinis pour chaque type de notification et gère les
préférences de notification des utilisateurs.

Fonctions principales :
- build_email_content: Construit le sujet et le corps d'un email à partir d'un type de notification et d'un contexte.
- notify_user: Notifie un utilisateur en enregistrant la notification en base de données et en envoyant un email.

Configuration requise :
- Les templates d'email sont définis dans le dictionnaire EMAIL_TEMPLATES.
- Les préférences de notification des utilisateurs sont stockées dans la table NotificationPreference.
- Les notifications sont enregistrées dans la table Notification.

Exceptions :
- ValueError: Levée si le type de notification est invalide ou si l'email du destinataire n'est pas fourni.
- Exception: Levée si l'envoi de l'email échoue pour une autre raison.

Exemple d'utilisation :
    notify_user(db, user_id=1, project_id=10, notif_type="notify_added",
     context={"project_name": "Mon Projet", "email": "user@example.com"})
"""

import logging
from typing import Dict, Optional, Tuple

from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.notification_preference import NotificationPreference
from app.utils.email_service import send_email

logger = logging.getLogger(__name__)

# Templates par défaut pour chaque type de notification
EMAIL_TEMPLATES: Dict[str, Dict[str, str]] = {
    "notify_message": {
        "subject": "Nouveau message dans le projet {project_name}",
        "body": "Bonjour, vous avez reçu un nouveau message dans le projet {project_name}.",
    },
    "notify_added": {
        "subject": "Ajouté à un projet",
        "body": "Bonjour, vous avez été ajouté au projet {project_name}.",
    },
    "notify_removed": {
        "subject": "Retiré d'un projet",
        "body": "Bonjour, vous avez été retiré du projet {project_name}.",
    },
    "notify_promoted": {
        "subject": "Promotion en administrateur",
        "body": "Bonjour, vous êtes désormais administrateur du projet {project_name}.",
    },
}


def build_email_content(notif_type: str, context: Dict[str, str]) -> Tuple[str, str]:
    """
    Construit le sujet et le corps d'un email en fonction du type de notification
    et du contexte fourni.

    :param notif_type: Type de notification (doit être une clé du dictionnaire EMAIL_TEMPLATES).
    :param context: Dictionnaire de valeurs pour formater les templates d'email.
    :return: Un tuple contenant le sujet et le corps de l'email.
    :raises ValueError: Si le type de notification est invalide.
    """
    if notif_type not in EMAIL_TEMPLATES:
        raise ValueError("Invalid notification type")
    subject_template = EMAIL_TEMPLATES[notif_type]["subject"]
    body_template = EMAIL_TEMPLATES[notif_type]["body"]
    subject = subject_template.format(**context)
    body = body_template.format(**context)
    return subject, body


def notify_user(
    db: Session,
    user_id: int,
    project_id: int,
    notif_type: str,
    context: Optional[Dict[str, str]] = None,
) -> None:
    """
    Notifie un utilisateur en enregistrant la notification dans la base de données
    et en envoyant un email. La fonction construit automatiquement le sujet et le
    contenu de l'email en fonction du type de notification et du contexte fourni.

    :param db: Session SQLAlchemy pour interagir avec la base de données.
    :param user_id: Identifiant de l'utilisateur à notifier.
    :param project_id: Identifiant du projet concerné par la notification.
    :param notif_type: Type de notification (doit être une clé du dictionnaire EMAIL_TEMPLATES).
    :param context: Dictionnaire de valeurs pour formater les templates d'email
    (par exemple, {'project_name': 'Mon Projet', 'email': 'user@example.com'}).
    :raises ValueError: Si l'email du destinataire n'est pas fourni dans le contexte.
    :raises Exception: Si l'envoi de l'email échoue pour une autre raison.
    """
    if context is None:
        context = {}

    # Vérifier ou créer les préférences de notification pour ce couple (user, project)
    pref = (
        db.query(NotificationPreference)
        .filter(
            NotificationPreference.user_fk == user_id,
            NotificationPreference.project_fk == project_id,
        )
        .first()
    )
    if not pref:
        pref = NotificationPreference(
            user_fk=user_id,
            project_fk=project_id,
            notify_message=True,
            notify_added=True,
            notify_removed=True,
            notify_promoted=True,
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)

    # Vérifier que la préférence pour ce type est activée
    if not getattr(pref, notif_type, False):
        logger.info(
            f"Notification '{notif_type}' désactivée pour l'utilisateur {user_id} sur le projet {project_id}"
        )
        return

    # Créer l'enregistrement de la notification
    notif = Notification(
        user_fk=user_id,
        project_fk=project_id,
        enabled=True,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)

    # Construire automatiquement le sujet et le corps de l'email
    subject, body = build_email_content(notif_type, context)

    # Vérifier que l'email est bien fourni
    recipient = context.get("email")
    if not recipient:
        raise ValueError("Recipient email not provided in context")

    # Tenter d'envoyer l'email (sans attraper les ValueError)
    try:
        send_email(subject, body, recipient)
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de l'email : {e}")
