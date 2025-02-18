from app.utils.security import hash_password, verify_password


def test_verify_password_correct():
    """
    Vérifie que verify_password retourne True lorsque le mot de passe est correct.
    """
    password = "securepassword123"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_verify_password_incorrect():
    """
    Vérifie que verify_password retourne False lorsque le mot de passe est incorrect.
    """
    password = "securepassword123"
    wrong_password = "wrongpassword"
    hashed_password = hash_password(password)

    assert verify_password(wrong_password, hashed_password) is False


def test_verify_password_empty_string():
    """
    Vérifie que verify_password retourne False avec un mot de passe vide.
    """
    hashed_password = hash_password("securepassword123")

    assert verify_password("", hashed_password) is False


def test_verify_password_hash_not_plaintext():
    """
    Vérifie que le mot de passe en clair ne correspond pas au hash directement.
    """
    password = "securepassword123"
    hashed_password = hash_password(password)

    assert password != hashed_password  # S'assure que le hash est différent du texte brut
