from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app

client = TestClient(app)


def test_get_all_users(db_session: Session, fake_user):
    """
    Teste la récupération de tous les utilisateurs.
    """
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert response.json() == {
        "users": [
            {
                "id": 1,
                "nom": "Test",
                "prenom": "User",
                "mail": "test@example.com",
            }
        ]
    }
