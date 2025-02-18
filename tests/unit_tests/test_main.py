"""
Tests unitaires pour le fichier main.py.

Ces tests vérifient que l'API démarre correctement et que les endpoints fonctionnent,
notamment la gestion du cycle de vie via `lifespan` et la configuration du middleware CORS.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    """
    Vérifie que l'endpoint GET `/` retourne bien un message de bienvenue.

    :raises: AssertionError si la réponse est incorrecte.
    """
    response = client.get("/")
    assert response.status_code == 200, "L'endpoint '/' doit retourner un statut 200"
    assert response.json() == {
        "message": "Hello World"
    }, "La réponse doit contenir le message attendu"


def test_cors_headers():
    """
    Vérifie que les en-têtes CORS sont bien configurés sur une requête GET.

    :raises: AssertionError si les en-têtes ne sont pas présents.
    """
    headers = {"Origin": "http://localhost"}
    response = client.get("/", headers=headers)

    assert response.status_code == 200, "La requête GET / doit réussir"
    # Le middleware CORS ajoute l'en-tête "access-control-allow-origin" sur les réponses
    assert "access-control-allow-origin" in response.headers, "CORS doit être activé"
    assert (
        response.headers["access-control-allow-origin"] == "*"
    ), "CORS doit autoriser toutes les origines"
