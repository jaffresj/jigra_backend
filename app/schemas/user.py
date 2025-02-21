# schemas/user.py

"""
Module définissant les schémas Pydantic pour la gestion des utilisateurs.

Ce module contient les schémas de base, d'inscription et de réponse pour les utilisateurs,
permettant de valider et de structurer les données utilisateurs dans le cadre d'une application.
"""
from typing import Optional

from pydantic import BaseModel, EmailStr, constr


class UserBase(BaseModel):
    """
    Schéma de base pour un utilisateur.

    Ce schéma définit les attributs fondamentaux d'un utilisateur, utilisés pour la validation des données.

    :param mail: Adresse email de l'utilisateur.
    :type mail: EmailStr
    """

    mail: EmailStr


class UserResponse(UserBase):
    """
    Schéma de réponse après création d'un utilisateur.

    Hérite de `UserBase` et inclut un identifiant unique pour l'utilisateur.

    :param id: Identifiant unique de l'utilisateur.
    :type id: int
    """

    id: int

    class Config:
        orm_mode = True


class UserSignup(BaseModel):
    """
    Schéma utilisé pour l'inscription d'un utilisateur.

    Ce schéma inclut les informations nécessaires à la création d'un compte utilisateur.

    :param prenom: Prénom de l'utilisateur.
    :type prenom: str
    :param nom: Nom de famille de l'utilisateur.
    :type nom: str
    :param mail: Adresse email de l'utilisateur.
    :type mail: EmailStr
    :param mot_de_passe: Mot de passe choisi par l'utilisateur.
    :type mot_de_passe: str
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
    mot_de_passe: constr(min_length=6)  # type: ignore


class ChangePasswordRequest(BaseModel):
    """
    Schéma utilisé pour la modification du mot de passe.

    :ivar str old_password: Ancien mot de passe.
    :ivar str new_password: Nouveau mot de passe.
    """

    old_password: str
    new_password: str
