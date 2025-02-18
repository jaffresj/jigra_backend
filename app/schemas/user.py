from pydantic import BaseModel, EmailStr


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
    :ivar str mot_de_passe: Mot de passe choisi par l'utilisateur.
    """

    prenom: str
    nom: str
    mail: EmailStr
    mot_de_passe: str
