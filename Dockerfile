# Utiliser une image Python 3.11 légère
FROM python:3.11-slim

# Empêcher la mise en cache des sorties Python (logs en temps réel)
ENV PYTHONUNBUFFERED=1

# Installer les dépendances système nécessaires
RUN apt-get update && \
    apt-get install -y curl build-essential && \
    rm -rf /var/lib/apt/lists/*

# Installer Poetry
RUN pip install poetry

# Définir le répertoire de travail
WORKDIR /app

# Copier les fichiers de configuration nécessaires pour Poetry
COPY pyproject.toml poetry.lock* README.md /app/

# Installer les dépendances sans installer le package courant
RUN poetry config virtualenvs.create false && \
    poetry install --without dev --no-root --no-interaction --no-ansi

# Copier l'ensemble du code source dans le container
COPY . /app

# Exécuter les tests présents dans le dossier /tests/
RUN poetry run pytest tests/

# Exposer le port par défaut (ici 8000 pour uvicorn)
EXPOSE 8000

# Commande pour démarrer l'application avec uvicorn
CMD ["poetry", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
