"""
Module définissant les schémas Pydantic pour l'entité Exemple.

Ces schémas sont utilisés pour la validation et la sérialisation des données
dans les endpoints FastAPI.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ExempleBase(BaseModel):
    """
    Schéma de base pour un exemple.

    :ivar str nom: Nom de l'exemple.
    :ivar Optional[str] description: Description facultative de l'exemple.
    """

    nom: str
    description: Optional[str] = None


class ExempleCreate(ExempleBase):
    """
    Schéma utilisé pour la création d'un exemple.

    Hérite de :class:`ExempleBase` et n'ajoute aucun champ supplémentaire.
    """

    pass


class ExempleResponse(ExempleBase):
    """
    Schéma utilisé pour la réponse de l'API contenant un exemple.

    :ivar int id: Identifiant unique de l'exemple.
    :ivar datetime date_creation: Date de création de l'exemple.
    """

    id: int
    date_creation: datetime

    class ConfigDict:
        """
        Configuration du schéma Pydantic.

        :cvar bool from_attributes: Permet la conversion auto d'un objet SQLAlchemy en Pydantic.
        """

        from_attributes = True  # Permet de convertir un objet SQLAlchemy en Pydantic
