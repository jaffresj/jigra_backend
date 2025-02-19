from sqlalchemy import Column, String, Text, CheckConstraint, event
from app.database.config import Base
from app.utils.config import settings

class Role(Base):
    """
    Modèle Role - Stocke les rôles des utilisateurs.

    Les rôles sont utilisés pour définir les permissions des utilisateurs.

    Attributes:
        nom (str): Nom du rôle.
        permission (str): Permissions associées au rôle.
    """
    __tablename__ = "role"

    nom = Column(String(255), primary_key=True)
    permission = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "nom IN ('chercheur', 'partenaire industriel')",
            name="role_nom_check"
        ),
    )

@event.listens_for(Role.__table__, "after_create")
def insert_default_roles(target, connection, **kw):
    # La table Role vient juste d'être créée
    # On insère les rôles par défaut
    connection.execute(target.insert(), [
        {"nom": "chercheur", "permission": None},
        {"nom": "partenaire industriel", "permission": None},
    ])
