"""
Module de tests pour la fonctionnalité WebSocket en temps réel.

Ce module contient des tests unitaires vérifiant :
- la connexion WebSocket,
- l'authentification par token,
- l'enregistrement et la diffusion de nouveaux messages,
- l'état initial du message (NON_LU).

## Fonctionnalités testées :
- ✅ Refus de connexion sans token (code=1008).
- ✅ Refus de connexion avec token invalide (code=1008).
- ✅ Connexion réussie avec token valide, récupération de l'historique (vide) et envoi d'un nouveau message.

Fixtures :
- `client` : Client de test FastAPI
- `db_session` : Session de base de données de test
- `user_in_db` : Création d'un utilisateur authentifiable

Tests :
- test_websocket_no_token
- test_websocket_invalid_token
- test_websocket_valid_token
"""

import pytest
from starlette.testclient import TestClient, WebSocketDisconnect

from app.models.user import User
from app.models.message import Message
from app.models.message_state import MessageStateEnum
from app.utils.security import create_access_token, hash_password


@pytest.fixture
def user_in_db(db_session):
    """
    Crée un utilisateur en base pour générer un jeton JWT valide
    """
    user = User(
        nom="UserWS",
        prenom="Tester",
        mail="user_ws@example.com",
        mot_de_passe=hash_password("password"),
    )
    db_session.add(user)
    db_session.commit()
    return user


def test_websocket_no_token(client: TestClient):
    """
    Vérifie qu'on reçoit un code 1008 si on ne fournit pas de token en query param
    """
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/api/v1/ws/123"):
            pass
    assert exc_info.value.code == 1008


def test_websocket_invalid_token(client: TestClient):
    """
    Vérifie qu'on reçoit un code 1008 si on fournit un token invalide
    """
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/api/v1/ws/123?token=TOKEN_INVALIDE"):
            pass
    assert exc_info.value.code == 1008


def test_websocket_valid_token(client: TestClient, db_session, user_in_db):
    """
    Vérifie qu'un utilisateur avec un token valide peut :
    - se connecter
    - recevoir l'historique (ici vide)
    - envoyer un message
    - le message est stocké en base et renvoyé à l'émetteur
    """
    project_id = 888
    token = create_access_token(data={"sub": str(user_in_db.id)})

    with client.websocket_connect(f"/api/v1/ws/{project_id}?token={token}") as websocket:
        # Historique initial => vide => pas de message à receive_json() tout de suite

        # Envoi d'un message
        content_sent = "Hello from test_websocket_valid_token"
        websocket.send_text(content_sent)

        # Réception du broadcast
        data = websocket.receive_json()
        assert data["content"] == content_sent
        assert data["user_id"] == user_in_db.id
        assert data["state"] == MessageStateEnum.NON_LU.value  # "Non lu"

    # Vérification en base
    messages_in_db = db_session.query(Message).all()
    assert len(messages_in_db) == 1
    assert messages_in_db[0].project_fk == project_id
    assert messages_in_db[0].content == content_sent
    assert messages_in_db[0].message_state_fk == MessageStateEnum.NON_LU
    assert messages_in_db[0].user_fk == user_in_db.id
