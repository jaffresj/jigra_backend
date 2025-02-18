from app.utils.security import hash_password, verify_password


def test_hash_password():
    """
    Vérifie que le hachage du mot de passe fonctionne correctement.
    """
    password = "securepassword123"
    hashed_password = hash_password(password)

    # Vérifie que le mot de passe haché est différent du mot de passe en clair
    assert password != hashed_password
    assert isinstance(hashed_password, str)


def test_hash_password_consistency():
    """
    Vérifie que le même mot de passe ne produit pas toujours le même hash.
    """
    password = "securepassword123"
    hash1 = hash_password(password)
    hash2 = hash_password(password)

    # Vérifie que les deux hash sont différents (bcrypt génère un salt unique)
    assert hash1 != hash2


def test_verify_password():
    """
    Vérifie que la fonction de vérification de mot de passe fonctionne.
    """
    password = "securepassword123"
    hashed_password = hash_password(password)

    # Vérifie que le mot de passe en clair correspond au hash
    assert verify_password(password, hashed_password)

    # Vérifie qu'un mot de passe incorrect ne correspond pas au hash
    assert not verify_password("wrongpassword", hashed_password)
