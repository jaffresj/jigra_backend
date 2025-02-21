"""
Modèle Project_Members - Association entre User et Project.

Permet d'affecter des utilisateurs à des projets.
"""

from sqlalchemy import Column, Integer, ForeignKey, Table

from app.database.config import Base

project_members = Table(
    "project_members",
    Base.metadata,
    Column("project_fk", Integer, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True),
    Column("user_fk", Integer, ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
)
