"""
V1 Router file
"""

from fastapi import APIRouter

from app.api.v1.auth import auth_router
from app.api.v1.notifications import notifications_router
from app.api.v1.project import project_routeur
from app.api.v1.users import users_router
from app.api.v1.files import files_router
from app.api.v1.websocket import websocket_router

v1_router = APIRouter(prefix="/v1")
v1_router.include_router(auth_router, tags=["auth"])
v1_router.include_router(users_router, tags=["users"])
v1_router.include_router(project_routeur, tags=["project"])
v1_router.include_router(files_router, tags=["files"])
v1_router.include_router(websocket_router, tags=["websocket"])
v1_router.include_router(notifications_router, tags=["notifications"])
