"""
Routes API pour la gestion des utilisateurs.

Permet la récupération et le changement de mot de passe.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.config import get_db
from app.models.user import User
from app.schemas.user import PasswordRecovery, PasswordReset
from app.utils.security import hash_password, verify_password, create_access_token, decode_access_token
from app.utils.email_service import send_password_reset_email

users_router = APIRouter(prefix="/users", tags=["users"])

@users_router.post("/recuperation_mot_de_passe", status_code=status.HTTP_200_OK)
def recover_password(password_recovery: PasswordRecovery, db: Session = Depends(get_db)):
    """
    Envoie un lien de récupération de mot de passe à l'utilisateur.
    """
    user = db.query(User).filter(User.mail == password_recovery.mail).first()
    if not user:
        raise HTTPException(status_code=400, detail="Mail not found")

    reset_token = create_access_token({"sub": user.mail})
    send_password_reset_email(user.mail, reset_token)
    return {"message": "Password reset email sent"}


@users_router.post("/changer_mot_de_passe", status_code=status.HTTP_200_OK)
def reset_password(password_reset: PasswordReset, db: Session = Depends(get_db)):
    """
    Change le mot de passe via un token de récupération.
    """
    try:
        payload = decode_access_token(password_reset.token)
        user_email = payload["sub"]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid token")

    user = db.query(User).filter(User.mail == user_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.mot_de_passe = hash_password(password_reset.mot_de_passe)
    db.commit()
    return {"message": "Password successfully changed"}
