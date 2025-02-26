"""
Module de tests unitaires pour la mise à jour des préférences de notification.

Ce module contient des tests unitaires pour vérifier que la mise à jour des préférences de notification
d'un utilisateur pour un projet donné fonctionne correctement en respectant les règles de gestion.

## Fonctionnalités testées :
- ✅ Mettre à jour les préférences de notification d'un utilisateur pour un projet existant.
- ❌ Mettre à jour les préférences de notification d'un utilisateur pour un projet inexistant.

## Fixtures :
- `notification_preference_fixture` : Crée une préférence de notification pour l'utilisateur de test.

## Tests :
- `test_update_notification_preferences_success` : Vérifie la mise à jour réussie des préférences de notification.
- `test_update_notification_preferences_not_found` : Vérifie la mise à jour des préférences de notification lorsqu'aucune préférence n'existe pour le projet.
"""
import pytest
from app.models.notification_preference import NotificationPreference
from app.utils.security import current_user

@pytest.fixture
def notification_preference_fixture(db_session, fake_user):
    """
    Crée une préférence de notification existante pour l'utilisateur de test.
    """
    project_id = 1
    preference = NotificationPreference(
        user_fk=fake_user.id,
        project_fk=project_id,
        notify_message=True,
        notify_added=True,
        notify_removed=True,
        notify_promoted=True
    )
    db_session.add(preference)
    db_session.commit()
    db_session.refresh(preference)
    return preference, project_id

def test_update_notification_preferences_success(client, db_session, fake_user, notification_preference_fixture):
    """
    Teste la mise à jour réussie des préférences de notification.
    """
    preference, project_id = notification_preference_fixture

    client.app.dependency_overrides[current_user] = lambda: fake_user

    update_payload = {
        "notify_message": False,
        "notify_added": False,
        "notify_removed": False,
        "notify_promoted": False
    }
    response = client.put(f"/api/v1/notifications/{project_id}/user", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["notify_message"] is False
    assert data["notify_added"] is False
    assert data["notify_removed"] is False
    assert data["notify_promoted"] is False

def test_update_notification_preferences_not_found(client, fake_user):
    """
    Teste la mise à jour des préférences de notification lorsqu'aucune préférence n'existe pour le projet.
    """
    project_id = 999  # Projet inexistant pour cet utilisateur

    client.app.dependency_overrides[current_user] = lambda: fake_user

    update_payload = {"notify_message": False}
    response = client.put(f"/api/v1/notifications/{project_id}/user", json=update_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Notification preferences not found"
