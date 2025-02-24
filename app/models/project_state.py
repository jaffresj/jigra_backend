"""
Modèle Project_State - Définit les états d’un projet.

Exemples d’états : "En cours", "Terminé", "Annulé".
"""

import enum

from sqlalchemy import Column, Enum, event

from app.database.config import Base


class ProjectStateEnum(str, enum.Enum):
    """
    Énumération des états possibles d'un projet.

    Cette énumération définit les différents états qu'un projet peut avoir, garantissant ainsi la cohérence
    des valeurs utilisées pour représenter l'état d'un projet.

    :param EN_COURS: État indiquant que le projet est en cours.
    :type EN_COURS: str
    :param TERMINE: État indiquant que le projet est terminé.
    :type TERMINE: str
    :param ANNULE: État indiquant que le projet est annulé.
    :type ANNULE: str
    """

    EN_COURS = "En cours"
    TERMINE = "Terminé"
    ANNULE = "Annulé"


class ProjectState(Base):
    """
    Modèle SQLAlchemy pour définir les différents états possibles d’un projet.

    Ce modèle représente les états qu'un projet peut avoir, tels que "En cours", "Terminé", "Annulé", etc.
    Chaque état est défini par une énumération pour garantir la cohérence des valeurs.

    :param state: Nom de l'état du projet (ex: "En cours", "Terminé", "Annulé").
    :type state: str
    """

    __tablename__ = "project_state"

    state = Column(Enum(ProjectStateEnum), primary_key=True)


@event.listens_for(ProjectState.__table__, "after_create")
def insert_default_project_states(target, connection, **kw):
    # La table ProjectState vient juste d'être créée
    # On insère les états par défaut
    connection.execute(
        target.insert(),
        [
            {"state": ProjectStateEnum.EN_COURS},
            {"state": ProjectStateEnum.TERMINE},
            {"state": ProjectStateEnum.ANNULE},
        ],
    )
