# tests/notification/test_notify_user.py

"""
Module de tests pour les fonctionnalités de notification utilisateur.

Ce module contient des tests unitaires pour la fonction `notify_user` qui
notifie les utilisateurs par email lorsque des événements spécifiques se
produisent dans un projet. Les tests couvrent différents scénarios,
y compris l'absence d'email dans le contexte, les préférences de
notification désactivées, et le succès de l'envoi de la notification.

Tests inclus :
- test_notify_user_no_email_in_context: Vérifie que la fonction lève une
  exception si l'email du destinataire n'est pas fourni dans le contexte.
- test_notify_user_preference_disabled: Vérifie que la fonction ne tente pas
  d'envoyer un email si la préférence de notification est désactivée.
- test_notify_user_success: Vérifie que la fonction envoie un email et
  enregistre une notification en base de données lorsque tout est configuré
  correctement.

Fixtures utilisées :
- db_session: Fournit une session SQLAlchemy de test.
- monkeypatch: Utilisé pour intercepter l'envoi d'email.

Exceptions :
- ValueError: Levée si l'email du destinataire n'est pas fourni dans le contexte.
"""

import pytest
from app.models.notification_preference import NotificationPreference
from app.models.notification import Notification
from app.utils.notification import notify_user, build_email_content


# On suppose que la fixture db_session existe et fournit une session SQLAlchemy de test.
# On utilise également monkeypatch pour intercepter l'envoi d'email.


def test_notify_user_no_email_in_context(db_session, monkeypatch):
    """
    Teste que la fonction `notify_user` lève une exception ValueError
    lorsque l'email du destinataire n'est pas fourni dans le contexte.

    :param db_session: Session SQLAlchemy de test.
    :param monkeypatch: Utilisé pour intercepter l'envoi d'email.
    """
    user_id = 1
    project_id = 1

    # Supprime toute préférence existante pour ce couple
    db_session.query(NotificationPreference).filter_by(
        user_fk=user_id, project_fk=project_id
    ).delete()
    db_session.commit()

    # Monkeypatch send_email pour éviter un envoi réel
    monkeypatch.setattr("app.utils.notification.send_email", lambda s, b, r: None)

    # Test avec un contexte sans email
    context = {"project_name": "Test Project"}

    with pytest.raises(ValueError) as excinfo:
        notify_user(
            db=db_session,
            user_id=user_id,
            project_id=project_id,
            notif_type="notify_added",
            context=context,  # Aucun email fourni
        )
    assert "Recipient email not provided" in str(excinfo.value)


def test_notify_user_preference_disabled(db_session, monkeypatch):
    """
    Teste que la fonction `notify_user` ne tente pas d'envoyer un email
    si la préférence de notification est désactivée pour le type de notification donné.

    :param db_session: Session SQLAlchemy de test.
    :param monkeypatch: Utilisé pour intercepter l'envoi d'email.
    """
    user_id = 1
    project_id = 1
    # Crée ou met à jour la préférence pour désactiver "notify_added"
    pref = (
        db_session.query(NotificationPreference)
        .filter_by(user_fk=user_id, project_fk=project_id)
        .first()
    )
    if not pref:
        pref = NotificationPreference(
            user_fk=user_id,
            project_fk=project_id,
            notify_message=True,
            notify_added=False,
            notify_removed=True,
            notify_promoted=True,
        )
        db_session.add(pref)
    else:
        pref.notify_added = False
    db_session.commit()
    call_flag = {"called": False}

    def fake_send_email(subject, body, recipient):
        call_flag["called"] = True

    monkeypatch.setattr("app.utils.notification.send_email", fake_send_email)
    notify_user(
        db=db_session,
        user_id=user_id,
        project_id=project_id,
        notif_type="notify_added",
        context={"project_name": "Test Project", "email": "user@example.com"},
    )
    assert call_flag["called"] is False


def test_notify_user_success(db_session, monkeypatch):
    """
    Teste que la fonction `notify_user` envoie un email et enregistre une
    notification en base de données lorsque tout est configuré correctement.

    :param db_session: Session SQLAlchemy de test.
    :param monkeypatch: Utilisé pour intercepter l'envoi d'email.
    """
    user_id = 1
    project_id = 1
    # Crée ou met à jour la préférence pour activer "notify_added"
    pref = (
        db_session.query(NotificationPreference)
        .filter_by(user_fk=user_id, project_fk=project_id)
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
        db_session.add(pref)
    else:
        pref.notify_added = True
    db_session.commit()
    call_flag = {"called": False}
    captured = {"subject": None, "body": None}

    def fake_send_email(subject, body, recipient):
        call_flag["called"] = True
        captured["subject"] = subject
        captured["body"] = body

    monkeypatch.setattr("app.utils.notification.send_email", fake_send_email)
    notify_user(
        db=db_session,
        user_id=user_id,
        project_id=project_id,
        notif_type="notify_added",
        context={"project_name": "Test Project", "email": "user@example.com"},
    )
    # Vérifie qu'une notification a été créée en base
    notif = db_session.query(Notification).filter_by(user_fk=user_id, project_fk=project_id).first()
    assert notif is not None
    assert call_flag["called"] is True

    expected_subject, expected_body = build_email_content(
        "notify_added", {"project_name": "Test Project", "email": "user@example.com"}
    )
    assert captured["subject"] == expected_subject
    assert captured["body"] == expected_body
