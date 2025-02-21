"""
Module pour générer l'authentification
"""

from datetime import timedelta

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.role import Role, RoleEnum
from app.models.user import User
from app.models.user_role import UserRole
from app.schemas.user import UserResponse, UserSignup
from app.utils.config import settings
from app.utils.security import (
    create_access_token,
    verify_password,
    hash_password,
    decode_access_token,
)

auth_router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@auth_router.post("/signup", response_model=UserResponse)
def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """
    Crée un nouveau compte utilisateur. Si le rôle n'existe pas en base mais est valide dans RoleEnum,
    il est créé automatiquement.

    :param user_data: Données d'inscription comprenant prenom, nom, mail, mot_de_passe.
    :type user_data: UserSignup
    :param db: Session SQLAlchemy injectée par dépendance.
    :type db: Session
    :return: Les informations du nouvel utilisateur inscrit.
    :rtype: UserResponse

    Si l'email est déjà utilisé, renvoie une erreur 401.
    Si le rôle n'est pas dans RoleEnum, renvoie une erreur 404.
    """

    # Vérifier si l'email existe déjà
    existing_user = db.query(User).filter(User.mail == user_data.mail).first()
    if existing_user:
        raise HTTPException(status_code=401, detail="Email already taken")

    # Vérifier si le rôle appartient bien à RoleEnum
    if user_data.role not in RoleEnum.__members__.values():
        raise HTTPException(status_code=404, detail="Role not found")

    # Vérifier si le rôle existe déjà en base, sinon le créer
    role = db.query(Role).filter(Role.nom == user_data.role).first()
    if not role:
        role = Role(
            nom=user_data.role, permission=""
        )  # Ajoute des permissions par défaut si nécessaire
        db.add(role)
        db.flush()

    # Hacher le mot de passe
    hashed_password = hash_password(user_data.mot_de_passe)

    # Créer le nouvel utilisateur (adapté aux champs requis)
    new_user = User(
        prenom=user_data.prenom,
        nom=user_data.nom,
        mail=str(user_data.mail),
        mot_de_passe=hashed_password,
    )

    db.add(new_user)
    db.flush()

    # Ajouter le rôle à l'utilisateur
    new_user_role = UserRole(user_fk=new_user.id, role_fk=role.nom)

    db.add(new_user_role)
    db.commit()
    db.refresh(new_user)
    return new_user


@auth_router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Authentifie un utilisateur et génère un jeton d'accès JWT.

    :param form_data: Données d'identification (email et mot de passe).
    :type form_data: OAuth2PasswordRequestForm
    :param db: Session SQLAlchemy injectée par dépendance.
    :type db: Session
    :raises HTTPException: Retourne une erreur 401 si l'email ou le mot de passe est incorrect.
    :return: Un dictionnaire contenant le jeton d'accès et son type.
    :rtype: dict
    """
    user = db.query(User).filter(User.mail == form_data.username).first()
    if not user or not verify_password(form_data.password, user.mot_de_passe):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    user_role = db.query(UserRole).filter(UserRole.user_fk == user.id).first()
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "mail": user.mail,
            "given_name": user.prenom,
            "family_name": user.nom,
            "role": user_role.role_fk,
        },
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return {"access_token": access_token, "token_type": "bearer"}


@auth_router.get("/me", response_model=UserResponse)
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    Récupère les informations de l'utilisateur authentifié.

    :param token: Jeton JWT fourni dans l'en-tête d'autorisation.
    :type token: str
    :param db: Session SQLAlchemy injectée par dépendance.
    :type db: Session
    :raises HTTPException: Retourne une erreur 401 si le jeton est invalide ou une erreur 404
     si l'utilisateur n'est pas trouvé.
    :return: Les informations de l'utilisateur authentifié.
    :rtype: UserResponse
    """
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    mail = payload.get("sub")
    if not mail:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.mail == mail).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@auth_router.get("/is_valid_token", response_model=bool)
def is_valid_token(token: str) -> bool:
    """
    Vérifie si le jeton JWT est valide.

    :param token: Jeton JWT à vérifier.
    :type token: str
    :return: True si le jeton est valide, False sinon.
    :rtype: bool
    """
    try:
        decode_access_token(token)
        return True
    except jwt.PyJWTError:
        return False
