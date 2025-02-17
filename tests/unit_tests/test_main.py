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


@pytest.mark.asyncio
async def test_lifespan(mocker):
    """
    Vérifie que la fonction `init_db()` est bien appelée au démarrage via `lifespan`.

    :param mocker: Pytest mocker pour intercepter les appels de `init_db`.
    :type mocker: pytest_mock.MockerFixture
    :raises: AssertionError si `init_db()` n'est pas appelé.
    """
    mock_init_db = mocker.patch("app.database.config.init_db")

    # Exécuter le cycle de vie de l'application de manière asynchrone
    async with app.lifespan(app):
        pass

    # Vérifier que init_db a bien été appelé une seule fois
    mock_init_db.assert_called_once(), "init_db() doit être appelé au démarrage de l'application"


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
