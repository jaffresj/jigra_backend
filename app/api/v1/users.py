"""
Routes API pour la gestion des utilisateurs.

Permet la récupération et le changement de mot de passe.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.user import User
from app.schemas.user import ChangePasswordRequest, PasswordRecovery, PasswordReset
from app.utils.email_service import send_password_reset_email
from app.utils.security import (
    current_user,
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.post("/recuperation_mot_de_passe", status_code=status.HTTP_200_OK)
def recover_password(password_recovery: PasswordRecovery, db: Session = Depends(get_db)):
    """
    Envoie un lien de récupération de mot de passe à l'utilisateur.
    """
    user = db.query(User).filter(User.mail == password_recovery.mail).first()
    if not user:
        raise HTTPException(status_code=400, detail="Mail not found")

    reset_token = create_access_token({"sub": str(user.id)})

    user_email = getattr(user, "mail")
    if not user_email:
        raise HTTPException(status_code=400, detail="Email not found")

    url = password_recovery.url
    if not url:
        raise HTTPException(status_code=400, detail="Invalid or missing URL")

    send_password_reset_email(user_email, reset_token, url)
    return {"message": "Password reset email sent"}


@users_router.post("/changer_mot_de_passe", status_code=status.HTTP_200_OK)
def reset_password(password_reset: PasswordReset, db: Session = Depends(get_db)):
    """
    Change le mot de passe via un token de récupération.
    """
    try:
        token_payload = decode_access_token(password_reset.token)
        user_id = token_payload["sub"]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.mot_de_passe = hash_password(password_reset.mot_de_passe)
    db.commit()
    return {"message": "Password successfully changed"}


@users_router.post("/modifier_mot_de_passe", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePasswordRequest,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    try:
        token_payload = decode_access_token(token)
        user_id = token_payload["sub"]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(payload.old_password, user.mot_de_passe):
        raise HTTPException(status_code=400, detail="Incorrect password")
    user.mot_de_passe = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password successfully changed"}


@users_router.get("/", response_model=dict)
def get_all_users(db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupérer la liste de tous les utilisateurs.

    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Liste des utilisateurs.
    :rtype: dict
    """
    users = db.query(User).all()
    users = [
        {
            "id": user.id,
            "nom": user.nom,
            "prenom": user.prenom,
            "mail": user.mail,
        }
        for user in users
    ]

    return {"users": users}
