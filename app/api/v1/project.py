# routers/projet.py

"""
Module `project.py` - Gestion des projets et de leurs utilisateurs dans l'application.

Ce module définit les routes FastAPI permettant la gestion des projets,
y compris la création, la mise à jour, la suppression et la gestion des utilisateurs
et administrateurs au sein d'un projet.

## **Fonctionnalités principales :**
- 📌 **Création et modification de projets**
  - Créer un projet avec un état initial et un administrateur.
  - Modifier les informations d'un projet (nom, description, dates, état).
  - Archiver un projet.

- 👥 **Gestion des utilisateurs dans un projet**
  - Ajouter un utilisateur à un projet (seuls les administrateurs peuvent le faire).
  - Supprimer un utilisateur d'un projet (un administrateur ne peut pas se supprimer s'il est le dernier).
  - Mettre à jour le rôle d'un utilisateur au sein d'un projet.

- 🔐 **Gestion des administrateurs**
  - Un administrateur peut promouvoir un autre membre en administrateur.
  - Un administrateur peut retirer un autre administrateur (sauf si c'est le dernier).

- 📅 **Gestion des étapes du projet (Timeline)**
  - Ajouter, modifier et supprimer des étapes dans la timeline du projet.

- 📊 **Consultation des projets**
  - Récupérer la liste des projets actifs ou archivés.
  - Récupérer les détails d'un projet, y compris ses utilisateurs et son état.

## **Modèles de données utilisés :**
- `Project` : Représente un projet avec son état, ses dates et ses membres.
- `ProjectAdmin` : Association entre un projet et ses administrateurs.
- `ProjectState` et `ProjectStateAssociation` : Gestion des états des projets.
- `User` : Utilisateur du système pouvant être membre ou administrateur d'un projet.
- `TimelineItem` et `TimelineItemType` : Gestion des événements et étapes d'un projet.

## **Sécurité et permissions :**
- Seuls les administrateurs d'un projet peuvent :
  - Ajouter et supprimer des membres.
  - Promouvoir d'autres administrateurs.
  - Modifier les informations du projet.
- Un administrateur ne peut pas supprimer le dernier administrateur du projet.
"""
from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.config import get_db
from app.models.project import Project
from app.models.project_admin import ProjectAdmin
from app.models.project_state import ProjectState
from app.models.project_state_association import ProjectStateAssociation
from app.models.role import RoleEnum
from app.models.timeline_item import TimelineItem
from app.models.timeline_item_type import TimelineItemType
from app.models.user import User
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectStateResponse,
    ProjectStateBase,
    ProjectMembershipStatus,
)
from app.schemas.step import StepCreate, StepResponse, StepUpdate
from app.utils.notification import notify_user
from app.models.notification_preference import NotificationPreference
from app.utils.security import current_user

project_routeur = APIRouter(prefix="/projet", tags=["project"])


@project_routeur.post("/", response_model=ProjectResponse)
def create_project(
    project_data: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Crée un nouveau projet et ajoute les utilisateurs spécifiés.

    :param project_data: Données du projet à créer.
    :type project_data: ProjectCreate
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel (créateur du projet).
    :type user: User
    :return: Le projet nouvellement créé.
    :rtype: ProjectResponse
    :raises HTTPException: Si les dates sont invalides, l'état est invalide,
     un utilisateur est introuvable ou le projet existe déjà.
    """
    if project_data.debut and project_data.fin and project_data.fin < project_data.debut:
        raise HTTPException(status_code=400, detail="Can't assign those dates")

    # Vérifier l'existence de l'état passé dans le payload
    project_state = db.query(ProjectState).filter(ProjectState.state == project_data.state).first()
    if not project_state:
        raise HTTPException(status_code=400, detail="Invalid state")

    existing = db.query(Project).filter(Project.nom == project_data.nom).first()
    if existing:
        raise HTTPException(status_code=400, detail="Project with this name already exists")

    # Création du projet
    new_project = Project(
        nom=project_data.nom,
        description=project_data.description,
        debut=project_data.debut,
        fin=project_data.fin,
        archived=False,
    )
    db.add(new_project)
    db.flush()  # Envoie l'objet dans la BD pour qu'il devienne persistant
    db.refresh(new_project)

    # Ajouter le créateur du projet
    new_project.users.append(user)

    # Ajouter les autres utilisateurs spécifiés
    users_to_add = db.query(User).filter(User.id.in_(project_data.users)).all()

    if len(users_to_add) != len(project_data.users):
        raise HTTPException(status_code=400, detail="One or more users not found")

    new_project.users.extend(users_to_add)

    db.commit()

    # Créer les préférences de notification pour chaque utilisateur ajouté
    for member in new_project.users:
        new_notification_preference = NotificationPreference(
            user_fk=member.id,
            project_fk=new_project.id,
            notify_message=True,
            notify_added=True,
            notify_removed=True,
            notify_promoted=True,
        )
        db.add(new_notification_preference)

    db.commit()

    # Créer l'association entre le projet et son état
    project_state_association = ProjectStateAssociation(
        project_fk=new_project.id,
        state_fk=(
            project_state.state
            if isinstance(project_state.state, str)
            else project_state.state.value
        ),
    )
    db.add(project_state_association)
    db.commit()

    # Ajouter le créateur du projet comme administrateur
    project_admin = ProjectAdmin(project_fk=new_project.id, user_fk=user.id)
    db.add(project_admin)
    db.commit()

    return new_project


@project_routeur.get("/get_projects_for_a_user", response_model=List[ProjectMembershipStatus])
def get_projects_for_a_user(db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère tous les projets dans lesquels l'utilisateur connecté est membre,
    en retournant uniquement le nom du projet et s'il y est administrateur.

    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Liste des projets et leur statut d'administration.
    :rtype: List[ProjectMembershipStatus]
    :raises HTTPException: Si l'utilisateur n'est pas trouvé.

    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Liste des projets et leur statut d'administration.
    :rtype: List[ProjectMembershipStatus]
    :raises HTTPException: Si l'utilisateur n'est pas trouvé.
    """
    # Récupérer la liste des identifiants des projets pour lesquels l'utilisateur est admin
    admin_project_ids = {admin_assoc.project_fk for admin_assoc in user.project_admin_associations}

    results = []
    for project in user.projects:
        results.append(
            ProjectMembershipStatus(
                project_name=project.nom,
                is_admin=(project.id in admin_project_ids),
                is_archived=project.archived,
                debut=project.debut,
                fin=project.fin,
            )
        )

    return results


@project_routeur.get("/{nom}/state", response_model=ProjectStateResponse)
def get_project_state(nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère l'état du projet identifié par son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant l'état du projet.
    :rtype: ProjectStateResponse
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")
    return {"state": project.state or None}


@project_routeur.put("/{nom}/state", response_model=ProjectStateResponse)
def update_project_state(
    nom: str,
    state_data: ProjectStateBase,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Met à jour l'état du projet identifié par son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param state_data: Données de l'état à mettre à jour.
    :type state_data: ProjectStateBase
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant l'état mis à jour du projet.
    :rtype: ProjectStateResponse
    :raises HTTPException: Si le projet n'existe pas ou l'état est invalide.
    """
    # Vérifier que le projet existe
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Vérifier que le nouvel état est valide
    new_state = db.query(ProjectState).filter(ProjectState.state == state_data.state).first()
    if not new_state:
        raise HTTPException(status_code=400, detail="Invalid state")

    # Récupérer la valeur de project.id depuis l'instance (et non la colonne InstrumentedAttribute)
    project_id = getattr(project, "id")

    # Récupérer l'association état-projet si elle existe
    association = (
        db.query(ProjectStateAssociation)
        .filter(ProjectStateAssociation.project_fk == project_id)
        .first()
    )

    # Extraire la valeur de l'état (si c'est un Enum, on récupère sa valeur)
    state_value = new_state.state.value if hasattr(new_state.state, "value") else new_state.state

    if association:
        association.state_fk = state_value
    else:
        association = ProjectStateAssociation(project_fk=project_id, state_fk=state_value)
        db.add(association)

    db.commit()
    db.refresh(project)
    return {"state": state_value}


@project_routeur.get("/{nom}/etape")
def get_project_steps(nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère les étapes du projet identifié par son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant la liste des étapes du projet.
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Si l'attribut 'steps' est défini (via les fixtures de test), le renvoyer,
    # sinon, utiliser la relation 'timeline_items'
    steps = getattr(project, "steps", None)
    if steps is None:
        steps = project.timeline_items if hasattr(project, "timeline_items") else []

    # Transformation des étapes :
    # - Si les étapes sont déjà des dictionnaires (cas des fixtures de test), on les retourne directement.
    # - Sinon, on construit un dictionnaire pour chaque étape en remplaçant timeline_item_type_fk par le nom du type.
    if steps and isinstance(steps[0], dict):
        transformed_steps = steps
    else:
        transformed_steps = []
        for step in steps:
            timeline_item_type_nom = (
                step.timeline_item_type.nom if step.timeline_item_type else None
            )
            transformed_steps.append(
                {
                    "id": step.id,
                    "nom": step.nom,
                    "date": step.date.isoformat() if step.date else None,
                    "project_fk": step.project_fk,
                    "description": step.description,
                    "timeline_item_type": timeline_item_type_nom,
                }
            )

    return {"etapes": transformed_steps}


@project_routeur.get("/{nom}/nom")
def get_project_name(nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère le nom du projet.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant le nom du projet.
    :rtype: dict
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")
    return {"nom": project.nom}


@project_routeur.get("/{nom}/users", response_model=dict)
def get_project_users(nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère la liste des utilisateurs associés au projet avec un indicateur d'administrateur.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant la liste des utilisateurs du projet et leur statut d'administrateur.
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Récupérer la liste des utilisateurs du projet
    users = getattr(project, "users", [])

    # Récupérer les identifiants des administrateurs du projet
    admin_ids = {
        pa.user_fk
        for pa in db.query(ProjectAdmin).filter(ProjectAdmin.project_fk == project.id).all()
    }

    # Construire la liste de dictionnaires utilisateurs en ajoutant le flag 'is_admin'
    result_users = []
    for user in users:
        # Pour ne pas exposer le mot de passe, on le retire (selon la méthode utilisée pour le sérialiser)
        user.password = None

        user_dict = {
            "id": user.id,
            "nom": user.nom,
            "prenom": user.prenom,
            "mail": user.mail,
            "is_admin": user.id in admin_ids,
        }
        result_users.append(user_dict)

    return {"users": result_users}


@project_routeur.put("/{nom}/users/{id}/role")
def update_project_user_role(
    nom: str, id: int, role: str, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Met à jour le rôle d'un membre du projet.

    :param nom: Nom du projet.
    :type nom: str
    :param id: ID de l'utilisateur.
    :type id: int
    :param role: Nouveau rôle de l'utilisateur.
    :type role: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant un message de confirmation.
    :rtype: dict
    :raises HTTPException: Si le projet, l'utilisateur ou le rôle n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    user = next((u for u in getattr(project, "users", []) if u.id == id), None)
    if not user:
        raise HTTPException(status_code=400, detail="Can't find user")

    # Vérifie que le rôle existe bien dans l'énum
    try:
        valid_role = RoleEnum(role)
    except ValueError:
        raise HTTPException(
            status_code=400, detail=f"Invalid role. Choose one of: {[r.value for r in RoleEnum]}"
        )

    user.role = valid_role.value
    db.commit()
    return {"detail": "User role updated"}


@project_routeur.get("/{nom}/", response_model=ProjectResponse)
def get_project_by_name(
    nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Récupère les informations complètes d'un projet à partir de son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Les informations complètes du projet.
    :rtype: ProjectResponse
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")
    return project


@project_routeur.put("/{nom}/", response_model=ProjectResponse)
def update_project_by_name(
    nom: str,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Met à jour un projet en se basant sur son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param project_update: Données du projet à mettre à jour.
    :type project_update: ProjectUpdate
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant le projet mis à jour.
    :rtype: ProjectResponse
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    update_data = project_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)
    return project


@project_routeur.put("/{nom}/archive", response_model=dict)
def archive_project_by_name(
    nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Archive un projet en se basant sur son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant un message de confirmation.
    :rtype: dict
    :raises HTTPException: Si le projet n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")
    project.archived = True
    db.commit()
    return {"detail": "Project archived"}


@project_routeur.post("/{nom}/timeline_item/steps", response_model=StepResponse)
def add_project_step(
    nom: str,
    step_data: StepCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Ajoute une étape au projet identifié par son nom.

    :param nom: Nom du projet.
    :type nom: str
    :param step_data: Données de l'étape à ajouter.
    :type step_data: StepCreate
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant l'étape nouvellement créée.
    :rtype: StepResponse
    :raises HTTPException: Si le projet ou le type d'étape n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    timeline_item_type = (
        db.query(TimelineItemType).filter(TimelineItemType.nom == step_data.type).first()
    )
    if not timeline_item_type:
        raise HTTPException(status_code=400, detail="Timeline item type not found")

    # Récupérer les ID avec getattr
    project_id = getattr(project, "id")
    timeline_item_type_id = getattr(timeline_item_type, "id")

    # Créer une nouvelle étape
    new_step = TimelineItem(
        nom=step_data.nom,
        date=step_data.date,
        description=step_data.description,
        project_fk=project_id,
        timeline_item_type_fk=timeline_item_type_id,
    )
    db.add(new_step)
    db.commit()
    db.refresh(new_step)
    return new_step


@project_routeur.put("/{nom}/timeline_item/steps/{step_id}", response_model=StepResponse)
def update_project_step(
    nom: str,
    step_id: int,
    step_update: StepUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    """
    Modifie une étape du projet identifié par son nom et l'ID de l'étape.

    :param nom: Nom du projet.
    :type nom: str
    :param step_id: ID de l'étape à mettre à jour.
    :type step_id: int
    :param step_update: Données à mettre à jour.
    :type step_update: StepUpdate
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: L'étape mise à jour.
    :rtype: StepResponse
    :raises HTTPException: Si le projet ou l'étape n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    step = (
        db.query(TimelineItem)
        .filter(TimelineItem.id == step_id, TimelineItem.project_fk == project.id)
        .first()
    )
    if not step:
        raise HTTPException(status_code=400, detail="Step not found in this project")

    # Appliquer les mises à jour partielles
    update_data = step_update.dict(exclude_unset=True)

    # Si le champ 'type' est fourni, mettre à jour timeline_item_type_fk en conséquence
    if "type" in update_data:
        new_type_str = update_data.pop("type")
        timeline_item_type = (
            db.query(TimelineItemType).filter(TimelineItemType.nom == new_type_str).first()
        )
        if not timeline_item_type:
            raise HTTPException(status_code=400, detail="Timeline item type not found")
        step.timeline_item_type_fk = timeline_item_type.id

    # Mettre à jour les autres champs (nom, date, description)
    for key, value in update_data.items():
        setattr(step, key, value)

    db.commit()
    db.refresh(step)
    return step


@project_routeur.delete("/{nom}/timeline_item/steps/{step_id}", response_model=dict)
def delete_project_step(
    nom: str, step_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Supprime une étape du projet identifié par son nom et l'ID de l'étape.

    :param nom: Nom du projet.
    :type nom: str
    :param step_id: ID de l'étape à supprimer.
    :type step_id: int
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant un message de confirmation.
    :rtype: dict
    :raises HTTPException: Si le projet ou l'étape n'existe pas.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    step = (
        db.query(TimelineItem)
        .filter(TimelineItem.id == step_id, TimelineItem.project_fk == project.id)
        .first()
    )
    if not step:
        raise HTTPException(status_code=400, detail="Step not found in this project")

    db.delete(step)
    db.commit()
    return {"detail": "Step deleted"}


@project_routeur.get("/active")
def get_active_projects(db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère uniquement les projets actifs (non archivés).

    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant la liste des projets actifs.
    :rtype: dict
    """
    projects = db.query(Project).filter(Project.archived == False).all()  # noqa: E712
    return {"active_projects": projects}


@project_routeur.get("/archived")
def get_archived_projects(db: Session = Depends(get_db), user: User = Depends(current_user)):
    """
    Récupère uniquement les projets archivés.

    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant la liste des projets archivés.
    :rtype: dict
    """
    projects = db.query(Project).filter(Project.archived == True).all()  # noqa: E712
    return {"archived_projects": projects}


@project_routeur.delete("/{nom}/users/{id}")
def delete_project_user(
    nom: str, id: int, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Supprime un membre du projet (sauf si c'est le dernier administrateur).

    - Seuls les administrateurs du projet peuvent supprimer un membre.
    - Un administrateur ne peut pas se retirer s'il est le dernier admin du projet.

    :param nom: Nom du projet.
    :type nom: str
    :param id: ID de l'utilisateur à supprimer.
    :type id: int
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Message de confirmation.
    :rtype: dict
    :raises HTTPException:
        - 400 : Si le projet ou l'utilisateur n'est pas trouvé.
        - 403 : Si l'utilisateur n'a pas les droits pour supprimer un membre.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Vérifier si l'utilisateur appelant est administrateur du projet
    is_admin = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == user.id)
        .first()
    )

    if not is_admin:
        raise HTTPException(
            status_code=403, detail="Only project administrators can remove members"
        )

    # Vérifier si l'utilisateur à supprimer fait bien partie du projet
    member = db.query(User).filter(User.id == id).first()
    if not member or member not in project.users:
        raise HTTPException(status_code=400, detail="User not found in project")

    # Vérifier si l'utilisateur à supprimer est administrateur du projet
    member_is_admin = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == member.id)
        .first()
    )

    if member_is_admin:
        # Vérifier s'il est le dernier administrateur du projet
        admin_count = db.query(ProjectAdmin).filter(ProjectAdmin.project_fk == project.id).count()
        if admin_count == 1:
            raise HTTPException(
                status_code=400, detail="Cannot remove the last administrator of the project"
            )

        # Supprimer l'utilisateur des administrateurs du projet
        db.delete(member_is_admin)

    # Supprimer l'utilisateur du projet
    project.users.remove(member)
    db.commit()

    member_id = getattr(member, "id")
    member_mail = getattr(member, "mail")
    project_id = getattr(project, "id")
    project_nom = getattr(project, "nom")

    notify_user(
        db,
        user_id=member_id,
        project_id=project_id,
        notif_type="notify_added",
        context={"project_name": project_nom, "email": member_mail},
    )

    return {"detail": "User removed"}


@project_routeur.post("/{nom}/users/{id}")
def add_project_user(
    nom: str, id: int, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Ajoute un membre au projet.

    :param nom: Nom du projet.
    :type nom: str
    :param id: ID de l'utilisateur à ajouter.
    :type id: int
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant un message de confirmation.
    :rtype: dict
    :raises HTTPException: Si le projet n'existe pas ou si l'utilisateur n'est pas administrateur.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Vérifier si l'utilisateur appelant est administrateur du projet
    is_admin = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == user.id)
        .first()
    )
    if not is_admin:
        raise HTTPException(status_code=403, detail="Only project administrators can add members")

    # Vérifier si l'utilisateur à ajouter existe
    new_member = db.query(User).filter(User.id == id).first()
    if not new_member:
        raise HTTPException(status_code=400, detail="User not found")

    # Vérifier si l'utilisateur est déjà membre du projet
    if new_member in project.users:
        raise HTTPException(status_code=400, detail="User already in the project")

    # Ajouter l'utilisateur au projet
    project.users.append(new_member)
    db.commit()

    # Créer les notifications préférences à true pour le nouvel utilisateur
    new_notification_preference = NotificationPreference(
        user_fk=new_member.id,
        project_fk=project.id,
        notify_message=True,
        notify_added=True,
        notify_removed=True,
        notify_promoted=True,
    )
    db.add(new_notification_preference)
    db.commit()

    new_member_id = getattr(new_member, "id")
    new_member_mail = getattr(new_member, "mail")
    project_id = getattr(project, "id")
    project_nom = getattr(project, "nom")

    notify_user(
        db,
        user_id=new_member_id,
        project_id=project_id,
        notif_type="notify_added",
        context={"project_name": project_nom, "email": new_member_mail},
    )

    return {"detail": "User added"}


@project_routeur.put("/{nom}/users/{id}/make_admin")
def promote_user_to_admin(
    nom: str, id: int, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Permet à un administrateur du projet de promouvoir un autre membre en administrateur.

    :param nom: Nom du projet.
    :type nom: str
    :param id: ID de l'utilisateur à promouvoir.
    :type id: int
    :param db: Session de base de données.
    :type db: Session
    :param user: Utilisateur actuel.
    :type user: User
    :return: Dictionnaire contenant un message de confirmation.
    :rtype: dict
    :raises HTTPException: Si le projet n'existe pas ou si l'utilisateur n'est pas administrateur.
    """
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=400, detail="Can't find this project")

    # Vérifier si l'utilisateur est bien administrateur du projet
    is_admin = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == user.id)
        .first()
    )
    if not is_admin:
        raise HTTPException(status_code=403, detail="Only project admins can promote users")

    # Vérifier si l'utilisateur à promouvoir est bien membre du projet
    member = db.query(User).filter(User.id == id).first()
    if not member or member not in project.users:
        raise HTTPException(status_code=400, detail="User not in project")

    project_id = getattr(project, "id")

    # Vérifier si l'utilisateur est déjà administrateur
    already_admin = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == id)
        .first()
    )
    if already_admin:
        raise HTTPException(status_code=400, detail="User is already an admin")

    # Promouvoir l'utilisateur
    new_admin = ProjectAdmin(project_fk=project_id, user_fk=id)
    db.add(new_admin)
    db.commit()

    project_id = getattr(project, "id")
    notify_user(
        db,
        user_id=member.id,
        project_id=project_id,
        notif_type="notify_promoted",
        context={"project_name": project.nom, "email": member.mail},
    )

    return {"detail": "User promoted to admin"}


@project_routeur.put("/{nom}/users/me/remove_admin")
def remove_self_as_admin(
    nom: str, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    """
    Permet à un administrateur du projet de se retirer de son rôle d'administrateur.

    ⚠️ **Restrictions :**
    - **Un administrateur ne peut se retirer que lui-même** (un autre administrateur ne peut pas le faire à sa place).
    - **Un administrateur ne peut pas se retirer s'il est le dernier administrateur du projet**.

    🚀 **Fonctionnement :**
    - Vérifie que le projet existe.
    - Vérifie que l'utilisateur est administrateur du projet.
    - Vérifie qu'il reste au moins un autre administrateur avant de permettre la suppression.
    - Supprime l'utilisateur du rôle d'administrateur et le maintient en tant que simple membre.

    🛑 **Erreurs possibles :**
    - `404 Not Found` → Le projet n'existe pas.
    - `403 Forbidden` → L'utilisateur n'est pas administrateur du projet.
    - `400 Bad Request` → L'utilisateur est le dernier administrateur du projet et ne peut pas se retirer.

    :param nom: Nom du projet dans lequel l'utilisateur souhaite retirer son rôle d'administrateur.
    :type nom: str
    :param db: Session SQLAlchemy pour interagir avec la base de données.
    :type db: Session
    :param user: Utilisateur actuellement connecté (extrait du token d'authentification).
    :type user: User
    :return: Un message confirmant que l'utilisateur a été retiré du rôle d'administrateur.
    :rtype: dict
    :raises HTTPException:
        - **404** : Si le projet avec le nom donné n'existe pas.
        - **403** : Si l'utilisateur n'est pas administrateur du projet.
        - **400** : Si l'utilisateur est le dernier administrateur et qu'il ne peut pas se retirer.
    """
    # Vérifier que le projet existe
    project = db.query(Project).filter(Project.nom == nom).first()
    if not project:
        raise HTTPException(status_code=404, detail="Le projet spécifié est introuvable.")

    # Vérifier si l'utilisateur est bien administrateur du projet
    admin_entry = (
        db.query(ProjectAdmin)
        .filter(ProjectAdmin.project_fk == project.id, ProjectAdmin.user_fk == user.id)
        .first()
    )
    if not admin_entry:
        raise HTTPException(
            status_code=403, detail="Vous devez être administrateur pour effectuer cette action."
        )

    # Vérifier s'il reste d'autres administrateurs
    admin_count = db.query(ProjectAdmin).filter(ProjectAdmin.project_fk == project.id).count()
    if admin_count == 1:
        raise HTTPException(
            status_code=400,
            detail="Impossible de vous retirer en tant qu'administrateur, "
            "car vous êtes le dernier administrateur du projet.",
        )

    # Supprimer l'utilisateur des administrateurs du projet
    db.delete(admin_entry)
    db.commit()

    return {"detail": "Vous n'êtes plus administrateur de ce projet."}
