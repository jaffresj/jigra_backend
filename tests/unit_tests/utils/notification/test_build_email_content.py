# tests/notification/test_build_email_content.py

"""
Module de tests pour la fonction `build_email_content`.

Ce module contient des tests unitaires pour la fonction `build_email_content`
qui construit le sujet et le corps d'un email en fonction d'un type de
notification et d'un contexte. Les tests couvrent les scénarios où le type
de notification est valide et où il est invalide.

Tests inclus :
- test_build_email_content_valid: Vérifie que la fonction construit correctement
  le sujet et le corps de l'email pour un type de notification valide.
- test_build_email_content_invalid_type: Vérifie que la fonction lève une
  exception ValueError pour un type de notification invalide.

Exceptions :
- ValueError: Levée si le type de notification est invalide.
"""

import pytest

from app.utils.notification import build_email_content, EMAIL_TEMPLATES


def test_build_email_content_valid():
    """
    Teste que la fonction `build_email_content` construit correctement
    le sujet et le corps de l'email pour un type de notification valide.

    Vérifie que les valeurs retournées correspondent aux templates formatés
    avec le contexte fourni.
    """
    notif_type = "notify_added"
    context = {"project_name": "Test Project", "email": "user@example.com"}
    subject, body = build_email_content(notif_type, context)
    expected_subject = EMAIL_TEMPLATES[notif_type]["subject"].format(**context)
    expected_body = EMAIL_TEMPLATES[notif_type]["body"].format(**context)
    assert subject == expected_subject
    assert body == expected_body


def test_build_email_content_invalid_type():
    """
    Teste que la fonction `build_email_content` construit correctement
    le sujet et le corps de l'email pour un type de notification valide.

    Vérifie que les valeurs retournées correspondent aux templates formatés
    avec le contexte fourni.
    """
    notif_type = "invalid_type"
    context = {"project_name": "Test Project", "email": "user@example.com"}
    with pytest.raises(ValueError) as excinfo:
        build_email_content(notif_type, context)
    assert "Invalid notification type" in str(excinfo.value)
