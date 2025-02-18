🚀 Démarrer le serveur

# Faire pip install poetry

# Lancez l’API avec Uvicorn :

#### poetry run uvicorn app.main:app --reload --host $HOST --port $PORT --reload

L’API sera disponible sur http://127.0.0.1:8000.
🖥️ Interface interactive

Accédez à la documentation interactive :

    Swagger UI → http://127.0.0.1:8000/docs
    Redoc → http://127.0.0.1:8000/redoc

# 📂 Arborescence du projet

📦 jigra-backend
 ┣ 📂 app
 ┃ ┣ 📂 api            # Routes API
 ┃ ┣ 📂 database       # Configuration SQLAlchemy
 ┃ ┣ 📂 models         # Modèles SQLAlchemy
 ┃ ┣ 📂 schemas        # Schémas Pydantic
 ┃ ┣ 📂 crud           # Logique métier
 ┃ ┣ 📂 utils          # Fonctions utilitaires
 ┃ ┣ 📜 main.py        # Point d’entrée FastAPI
 ┣ 📂 tests            # Tests unitaires et d’intégration
 ┣ 📜 .env             # Variables d’environnement
 ┣ 📜 pyproject.toml   # Dépendances gérées avec Poetry
 ┣ 📜 README.md        # Documentation du projet


# 🛠 Variables d’environnement

Le projet utilise un fichier .env pour stocker les configurations sensibles :

DATABASE_URL=sqlite:///./db.sqlite
SECRET_KEY=your_secret_key

#### Chargez les variables avec python-dotenv.


# 🧪 Tests et qualité du code

Lancer les tests unitaires :

#### poetry run pytest tests/


# Variable d'environnement

# 🔧 Configuration de la base de données
DATABASE_URL=sqlite:///./db.sqlite

# 🔑 Clé secrète pour JWT / Authentification (Génère une clé forte en prod)
SECRET_KEY=supersecretkey
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ⚙️ Mode de l'application (dev ou prod)
APP_ENV=development

# 🚀 Configuration du serveur
HOST=127.0.0.1
PORT=8000
RELOAD=True
TEST_DATABASE_URL = "sqlite:///test.sqlite"
DATABASE_URL = "sqlite:///db.sqlite"
