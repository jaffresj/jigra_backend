"""
Point d'entrée principal de l'API FastAPI.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api import api_router
from app.database.config import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestionnaire du cycle de vie de l'application.

    - Initialise la base de données au démarrage.
    - Peut être étendu pour fermer des connexions ou gérer des ressources.

    :param app: Instance FastAPI.
    :type app: FastAPI
    :yield: None
    """
    init_db()  # Exécuter au démarrage
    yield  # Pause ici jusqu'à l'arrêt de l'application


app = FastAPI(lifespan=lifespan)


# Middleware CORS pour autoriser toutes les origines
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routes de l'API
app.include_router(api_router, tags=["api"])


@app.get("/")
async def root():
    """
    Point d'entrée de l'API.

    :return: Un message de bienvenue.
    :rtype: dict
    """
    return {"message": "Hello World"}
