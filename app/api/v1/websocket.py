"""
WebSocket pour gérer les messages en temps réel dans un projet,
avec historique limité à 200 et vérification anti-collision sur l'UUID.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import Dict, List
import uuid

from app.database.config import get_db
from app.utils.security import decode_access_token
from app.models.message import Message
from app.models.message_state import MessageStateEnum

websocket_router = APIRouter()

# Stockage des connexions par projet
connections: Dict[int, List[WebSocket]] = {}


@websocket_router.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: int, db: Session = Depends(get_db)):
    """
    WebSocket pour gérer les messages en temps réel pour un projet donné.
    Le token JWT doit être envoyé en paramètre de query : ?token=xxx

    :param websocket: Connexion WebSocket.
    :type websocket: WebSocket
    :param project_id: ID du projet.
    :type project_id: int
    :param db: Session SQLAlchemy injectée par dépendance.
    :type db: Session
    """

    # 1) Récupération du token dans la query string
    token = websocket.query_params.get("token", "")
    if not token:
        # On ferme la connexion si le token est manquant
        await websocket.close(code=1008)  # 1008 = Policy Violation
        return

    # 2) Décodage du JWT
    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except Exception:
        await websocket.close(code=1008)
        return

    # 3) Accepter la connexion WebSocket
    await websocket.accept()

    # 4) Stocker cette connexion pour le projet courant
    if project_id not in connections:
        connections[project_id] = []
    connections[project_id].append(websocket)

    # 5) Récupérer l'historique des messages, limité aux 200 derniers
    #    On part du principe qu'on veut les "plus récents" => .desc()
    old_messages = (
        db.query(Message)
        .filter(Message.project_fk == project_id)
        .order_by(Message.id.desc())  # On trie du plus récent au plus ancien
        .limit(200)  # On récupère un maximum de 200
        .all()
    )
    # On renvoie dans l'ordre chronologique (du plus ancien au plus récent)
    old_messages.reverse()

    for msg in old_messages:
        await websocket.send_json(
            {
                "id": str(msg.id),
                "content": msg.content,
                "user_id": msg.user_fk,
                "state": msg.message_state_fk.value,
            }
        )

    # 6) Boucle de réception des nouveaux messages
    try:
        while True:
            data = await websocket.receive_text()

            # 6a) Générer un UUID en s’assurant qu’il n’est pas déjà en base (extrêmement rare, mais défensif)
            #     Tant que l'ID existe déjà, on en regénère un.
            new_id = None
            while True:
                candidate_id = uuid.uuid4()
                existing = db.query(Message).filter_by(id=candidate_id).first()
                if not existing:
                    new_id = candidate_id
                    break

            # 6b) Créer un nouveau message
            new_message = Message(
                id=new_id,
                content=data,
                project_fk=project_id,
                user_fk=user_id,
                message_state_fk=MessageStateEnum.NON_LU,  # État par défaut
            )
            db.add(new_message)
            db.commit()

            # 6c) Préparer le payload pour diffusion
            payload_dict = {
                "id": str(new_message.id),
                "content": new_message.content,
                "user_id": new_message.user_fk,
                "state": new_message.message_state_fk.value,
            }

            # 7) Diffuser à tous les sockets du même projet
            for connection in connections[project_id]:
                await connection.send_json(payload_dict)

    except WebSocketDisconnect:
        # 8) Nettoyer la liste des connexions
        connections[project_id].remove(websocket)
