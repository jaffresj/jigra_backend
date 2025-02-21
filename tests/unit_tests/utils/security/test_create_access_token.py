from datetime import timedelta, datetime, timezone

import jwt
import pytest

from app.utils.config import settings
from app.utils.security import create_access_token, decode_access_token


def test_create_access_token_valid():
    """
    Vérifie que create_access_token génère un JWT valide et décodable.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data, expires_delta=timedelta(minutes=30))

    assert isinstance(token, str)

    decoded_data = decode_access_token(token)
    assert decoded_data["sub"] == "test@example.com"
    assert "exp" in decoded_data  # Vérifie que l'expiration est présente


def test_create_access_token_expiration():
    """
    Vérifie que le token généré contient une date d'expiration correcte.
    """
    data = {"sub": "test@example.com"}
    expire_time = timedelta(minutes=5)
    token = create_access_token(data, expires_delta=expire_time)

    decoded_data = decode_access_token(token)
    exp_timestamp = decoded_data["exp"]

    # Convertir expected_exp en datetime UTC-aware
    expected_exp = datetime.utcnow().replace(tzinfo=timezone.utc) + expire_time

    assert datetime.fromtimestamp(exp_timestamp, tz=timezone.utc) >= expected_exp - timedelta(
        seconds=5
    )
    assert datetime.fromtimestamp(exp_timestamp, tz=timezone.utc) <= expected_exp + timedelta(
        seconds=5
    )


def test_create_access_token_no_expiration():
    """
    Vérifie que create_access_token utilise la durée d'expiration par défaut si non spécifiée.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data)

    decoded_data = decode_access_token(token)
    assert "exp" in decoded_data

    exp_timestamp = decoded_data["exp"]
    default_expiration = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # Convertir `expected_exp` en datetime UTC-aware
    expected_exp = datetime.utcnow().replace(tzinfo=timezone.utc) + default_expiration

    assert datetime.fromtimestamp(exp_timestamp, tz=timezone.utc) >= expected_exp - timedelta(
        seconds=5
    )
    assert datetime.fromtimestamp(exp_timestamp, tz=timezone.utc) <= expected_exp + timedelta(
        seconds=5
    )


def test_create_access_token_invalid_secret():
    """
    Vérifie que le token ne peut pas être décodé avec un mauvais secret.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data, expires_delta=timedelta(minutes=30))

    with pytest.raises(jwt.InvalidSignatureError):
        jwt.decode(token, "wrong_secret", algorithms=[settings.ALGORITHM])


def test_create_access_token_invalid_algorithm():
    """
    Vérifie que le token ne peut pas être décodé avec un mauvais algorithme.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data, expires_delta=timedelta(minutes=30))

    with pytest.raises(jwt.InvalidAlgorithmError):
        jwt.decode(token, settings.SECRET_KEY, algorithms=["HS384"])  # Mauvais algo
