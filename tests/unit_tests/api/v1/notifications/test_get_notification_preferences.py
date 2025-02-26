"""
Module de tests unitaires pour la récupération des préférences de notification d'un utilisateur pour un projet donné.

Ce module contient des tests unitaires pour vérifier que la récupération des préférences de notification d'un utilisateur 
pour un projet donné fonctionne correctement en respectant les règles de gestion.

## Fonctionnalités testées :
- ✅ Récupérer les préférences de notification d'un utilisateur pour un projet existant.
- ❌ Récupérer les préférences de notification d'un utilisateur pour un projet inexistant.

## Fixtures :
- `notification_preference_fixture` : Crée une préférence de notification pour l'utilisateur de test.

## Tests :
- `test_get_notification_preferences_success` : Vérifie la récupération des préférences de notification lorsque celles-ci existent.
- `test_get_notification_preferences_not_found` : Vérifie la récupération des préférences de notification lorsqu'aucune préférence n'existe pour le projet. 
"""
import pytest
from app.models.notification_preference import NotificationPreference
from app.utils.security import current_user

@pytest.fixture
def notification_preference_fixture(db_session, fake_user):
    """
    Crée une préférence de notification pour l'utilisateur de test.
    """
    project_id = 1
    preference = NotificationPreference(
        user_fk=fake_user.id,
        project_fk=project_id,
        notify_message=True,
        notify_added=False,
        notify_removed=True,
        notify_promoted=False
    )
    db_session.add(preference)
    db_session.commit()
    db_session.refresh(preference)
    return preference, project_id

def test_get_notification_preferences_success(client, db_session, fake_user, notification_preference_fixture):
    """
    Teste la récupération des préférences de notification lorsque celles-ci existent.
    """
    preference, project_id = notification_preference_fixture

    # Surcharge de la dépendance pour retourner l'utilisateur de test
    client.app.dependency_overrides[current_user] = lambda: fake_user

    response = client.get(f"/api/v1/notifications/{project_id}/user/")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == preference.id
    assert data["user_fk"] == fake_user.id
    assert data["project_fk"] == project_id
    assert data["notify_message"] is True
    assert data["notify_added"] is False
    assert data["notify_removed"] is True
    assert data["notify_promoted"] is False

def test_get_notification_preferences_not_found(client, fake_user):
    """
    Teste la récupération des préférences de notification lorsqu'aucune préférence n'existe pour le projet.
    """
    project_id = 999  # Projet inexistant pour cet utilisateur

    client.app.dependency_overrides[current_user] = lambda: fake_user

    response = client.get(f"/api/v1/notifications/{project_id}/user/")
    assert response.status_code == 404
    assert response.json()["detail"] == "Notification preferences not found"
