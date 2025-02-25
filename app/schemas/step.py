"""
Module définissant les schémas Pydantic pour la gestion des étapes (Timeline Items de type Step).

Ce module contient les schémas de base, de création, de mise à jour et de réponse pour les étapes,
permettant de valider et de gérer les données des étapes dans le cadre d'un projet.
"""

from datetime import date, datetime
from typing import Optional
from app.models.timeline_item_type import TimelineItemTypeEnum
from pydantic import BaseModel, field_validator


class StepBase(BaseModel):
    """
    Schéma de base pour une étape (Timeline Item de type Step).

    Ce schéma définit les attributs fondamentaux d'une étape, utilisés pour la validation des données.

    :param nom: Nom de l'étape.
    :type nom: str
    :param date: Date de l'étape au format ISO 8601.
    :type date: date
    :param description: Description de l'étape.
    :type description: Optional[str]
    """

    type: str = TimelineItemTypeEnum.REUNION
    nom: str
    date: date
    description: Optional[str] = None


class StepCreate(StepBase):
    """
    Schéma utilisé lors de la création d'une étape.

    Hérite de `StepBase` et est utilisé pour valider les données lors de la création d'une nouvelle étape.
    """

    pass


class StepUpdate(BaseModel):
    """
    Schéma utilisé pour la mise à jour partielle d'une étape.

    Tous les champs sont optionnels pour permettre une mise à jour partielle des attributs d'une étape.

    :param nom: Nom de l'étape, optionnel lors de la mise à jour.
    :type nom: Optional[str]
    :param date: Date de l'étape au format ISO 8601, optionnelle lors de la mise à jour.
    :type date: Optional[date]
    :param description: Description de l'étape, optionnelle lors de la mise à jour.
    :type description: Optional[str]
    """

    type: Optional[str] = TimelineItemTypeEnum.REUNION
    nom: Optional[str] = None
    date: Optional[date | datetime] = None
    description: Optional[str] = None

    @field_validator("date", mode="before")
    def parse_date(cls, value):
        """
        Permet de convertir une chaîne de type "YYYY-MM-DD" en date Python.

        Cette méthode est utilisée pour valider et convertir les valeurs de date avant leur traitement.

        :param value: Chaîne représentant une date au format "YYYY-MM-DD".
        :type value: str
        :return: Objet date Python correspondant à la chaîne fournie.
        :rtype: Optional[date]
        """
        if value is None or isinstance(value, date):
            return value
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise ValueError("Date format must be YYYY-MM-DD")


class StepResponse(StepBase):
    """
    Schéma de réponse pour une étape.

    Ce schéma inclut un identifiant unique pour l'étape et est utilisé pour formater les réponses de l'API.

    :param id: Identifiant unique de l'étape.
    :type id: int
    """

    id: int

    class Config:
        orm_mode = True
