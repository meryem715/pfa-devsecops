# Dockerfile NAÏF (volontairement non durci) - version de départ de la phase 1.
# FAILLE V4 (volontaire) : image de base complète + exécution en root.
# Sera durci en phase 3 (image slim, utilisateur non-root).

# Image de base : Python 3.12, version COMPLÈTE (~1 Go, beaucoup de paquets).
FROM python:3.12

# Dossier de travail dans l'image.
WORKDIR /app

# On copie d'abord SEULEMENT requirements.txt, puis on installe.
# Ainsi, Docker ne réinstalle les dépendances que si ce fichier change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# On copie ensuite le reste du code (app.py, templates/).
COPY . .

# Port utilisé par l'application dans le conteneur.
ENV PORT=5000
EXPOSE 5000

# Commande lancée au démarrage du conteneur.
# L'application tourne en root : c'est la faille V4.
CMD ["python", "app.py"]