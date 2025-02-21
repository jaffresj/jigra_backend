from datetime import timedelta

import jwt
import pytest

from app.utils.security import create_access_token, decode_access_token


def test_decode_access_token_valid():
    """
    Vérifie que decode_access_token décode correctement un token JWT valide.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data, expires_delta=timedelta(minutes=10))
    payload = decode_access_token(token)
    assert payload["sub"] == "test@example.com"
    assert "exp" in payload


def test_decode_access_token_invalid_token():
    """
    Vérifie que decode_access_token lève une exception pour un token mal formé.
    """
    invalid_token = "invalid.token.value"
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(invalid_token)


def test_decode_access_token_expired():
    """
    Vérifie que decode_access_token lève une exception pour un token expiré.
    """
    data = {"sub": "test@example.com"}
    token = create_access_token(data, expires_delta=timedelta(seconds=-1))
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
