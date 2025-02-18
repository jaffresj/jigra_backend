"""
V1 Router file
"""

from fastapi import APIRouter

from app.api.v1.auth import auth_router

v1_router = APIRouter(prefix="/v1", tags=["v1"])
v1_router.include_router(auth_router, tags=["auth"])
