# schemas/project.py

"""
Module définissant les schémas Pydantic pour la gestion des projets.

Ce module contient les schémas de base, de création, de mise à jour et de réponse pour les projets,
permettant de valider et de gérer les données des projets dans le cadre d'une application.
"""

from datetime import date
from typing import List, Optional

from pydantic import BaseModel


class ProjectBase(BaseModel):
    """
    Schéma de base pour un projet.

    Ce schéma définit les attributs fondamentaux d'un projet, utilisés pour la validation des données.

    :param nom: Nom du projet.
    :type nom: str
    :param description: Description du projet.
    :type description: Optional[str]
    :param debut: Date de début du projet.
    :type debut: Optional[date]
    :param fin: Date de fin prévue du projet.
    :type fin: Optional[date]
    """

    nom: str
    description: Optional[str] = None
    debut: Optional[date] = None
    fin: Optional[date] = None


class ProjectCreate(ProjectBase):
    """
    Schéma utilisé pour la création d'un projet.

    Hérite de `ProjectBase` et inclut des champs supplémentaires pour la création d'un projet.

    :param users: Liste des identifiants des utilisateurs associés au projet.
    :type users: List[int]
    :param state: État initial du projet (ex: "En cours").
    :type state: str
    """

    users: List[int]
    state: str


class ProjectUpdate(BaseModel):
    """
    Schéma utilisé pour la mise à jour d'un projet.

    Tous les champs sont optionnels pour permettre une mise à jour partielle des attributs d'un projet.

    :param nom: Nom du projet, optionnel lors de la mise à jour.
    :type nom: Optional[str]
    :param description: Description du projet, optionnelle lors de la mise à jour.
    :type description: Optional[str]
    :param debut: Date de début du projet, optionnelle lors de la mise à jour.
    :type debut: Optional[date]
    :param fin: Date de fin prévue du projet, optionnelle lors de la mise à jour.
    :type fin: Optional[date]
    :param archived: Indique si le projet est archivé, optionnel lors de la mise à jour.
    :type archived: Optional[bool]
    :param users: Liste des identifiants des utilisateurs associés au projet, optionnelle lors de la mise à jour.
    :type users: Optional[List[int]]
    :param state: État du projet, optionnel lors de la mise à jour.
    :type state: Optional[str]
    """

    nom: Optional[str] = None
    description: Optional[str] = None
    debut: Optional[date] = None
    fin: Optional[date] = None
    archived: Optional[bool] = None
    state: Optional[str] = None


class ProjectResponse(ProjectBase):
    """
    Schéma de réponse pour un projet.

    Ce schéma inclut un identifiant unique pour le projet et est utilisé pour formater les réponses de l'API.

    :param id: Identifiant unique du projet.
    :type id: int
    :param archived: Indique si le projet est archivé.
    :type archived: bool
    :param state: État actuel du projet.
    :type state: Optional[str]
    """

    id: int
    archived: bool
    state: Optional[str] = None

    class Config:
        orm_mode = True


class ProjectStateBase(BaseModel):
    """
    Schéma de base pour l'état d'un projet.

    Ce schéma définit l'état d'un projet, utilisé pour la validation des données.

    :param state: Nom de l'état (ex: "En cours", "Terminé", "Annulé").
    :type state: Optional[str]
    """

    state: Optional[str] = None


class ProjectStateResponse(ProjectStateBase):
    """
    Schéma de réponse pour l'état d'un projet.

    Ce schéma est utilisé pour formater les réponses concernant l'état d'un projet.

    :param state: Nom de l'état du projet.
    :type state: Optional[str]
    """

    state: Optional[str] = None

    class Config:
        orm_mode = True


class ProjectMembershipStatus(BaseModel):
    """
    Schéma de sortie décrivant la participation d'un utilisateur à un projet.

    :param project_name: Nom du projet.
    :type project_name: str
    :param is_admin: Indique si l'utilisateur est administrateur du projet.
    :type is_admin: bool
    :param is_archived: Indique si le projet est archivé.
    :type is_archived: bool
    :param debut: Date de début du projet.
    :type debut: date
    :param fin: Date de fin du projet.
    :type fin: date
    """

    project_name: str
    is_admin: bool
    is_archived: bool
    debut: date
    fin: date
