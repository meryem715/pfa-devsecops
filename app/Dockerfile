# Dockerfile DURCI (phase 3) : image minimale + utilisateur non-root.

# Image de base MINIMALE : Python 3.12 slim (~150 Mo au lieu de ~1 Go).
FROM python:3.12-slim
# Installer les mises à jour Debian disponibles
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app

# Dépendances d'abord (couche mise en cache tant que requirements.txt ne change pas).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code applicatif.
COPY . .

# Création d'un utilisateur non-root et attribution des droits sur /app.
RUN useradd --create-home appuser && chown -R appuser /app

# On bascule sur cet utilisateur : l'app ne tourne plus en root (corrige V4).
USER appuser

ENV PORT=5000
EXPOSE 5000

CMD ["sh", "-c", "python -c 'from app import init_db; init_db()' && exec gunicorn --bind 0.0.0.0:${PORT:-5000} app:app"]