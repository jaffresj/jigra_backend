from typing import Optional
from pydantic import BaseModel, EmailStr, constr


class UserBase(BaseModel):
    """
    Schéma de base d'un utilisateur.
    """

    mail: EmailStr


class UserResponse(UserBase):
    """
    Schéma de réponse après création d'un utilisateur.
    """

    id: int

    class Config:
        from_attributes = True


class UserSignup(BaseModel):
    """
    Schéma de création d'un compte utilisateur pour l'inscription.

    :ivar str prenom: Prénom de l'utilisateur.
    :ivar str nom: Nom de famille de l'utilisateur.
    :ivar EmailStr mail: Adresse email de l'utilisateur.
    :ivar str role: Rôle de l'utilisateur (chercheur, partenaire industriel).
    :ivar str mot_de_passe: Mot de passe choisi par l'utilisateur.
    """

    prenom: str
    nom: str
    mail: EmailStr
    role: str
    mot_de_passe: str

class PasswordRecovery(BaseModel):
    """
    Schéma utilisé pour la récupération de mot de passe.

    :ivar EmailStr mail: Adresse email de l'utilisateur.
    :ivar Optional[str] url: URL à utiliser pour la réinitialisation du mot de passe.
    """

    mail: EmailStr
    url: Optional[str] = None


class PasswordReset(BaseModel):
    """
    Schéma utilisé pour le changement de mot de passe via un token.

    :ivar str token: Token de récupération de mot de passe.
    :ivar str mot_de_passe: Nouveau mot de passe.
    """

    token: str
    mot_de_passe: constr(min_length=6)

class ChangePasswordRequest(BaseModel):
    """
    Schéma utilisé pour la modification du mot de passe.

    :ivar str old_password: Ancien mot de passe.
    :ivar str new_password: Nouveau mot de passe.
    """

    old_password: str
    new_password: str