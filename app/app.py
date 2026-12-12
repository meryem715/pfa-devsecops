
"""
Carnet de notes - application de démonstration du PFA DevSecOps.

Application Flask utilisant PostgreSQL et AWS Secrets Manager
simulé avec Floci.

Ce projet contient une vulnérabilité V2 volontaire
pour démontrer la détection de secrets dans le pipeline.
Ne pas utiliser tel quel en production.
"""

import os

import boto3
import psycopg
from flask import Flask, jsonify, redirect, render_template, request, url_for


app = Flask(__name__)


# ==========================================================
# V2 - FAUSSE CLÉ VOLONTAIRE (démonstration Gitleaks)
# ==========================================================

# Cette valeur est fictive et ne donne accès à aucun service.
# Elle est conservée pour les tests de détection de secrets.

API_TOKEN = "xB3kR8nQ2wZ7vP1pL5mT9cB4yH6dG0sJ2uE8iO4qW7a"


# ==========================================================
# V6 - GESTION SÉCURISÉE DU MOT DE PASSE POSTGRESQL
# ==========================================================

def get_db_password():
    """Récupère le mot de passe PostgreSQL depuis Floci Secrets Manager."""

    client = boto3.client(
        "secretsmanager",
        endpoint_url=os.environ["AWS_ENDPOINT_URL"],
        region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
    )

    response = client.get_secret_value(
        SecretId="pfa/postgres/password"
    )

    return response["SecretString"]


# Configuration PostgreSQL (sans mot de passe codé en dur).
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": os.environ.get("DB_PORT", "5432"),
    "dbname": os.environ.get("DB_NAME", "notes"),
    "user": os.environ.get("DB_USER", "notes_user"),
}


def get_db():
    """Ouvre une connexion PostgreSQL avec le mot de passe du gestionnaire de secrets."""

    return psycopg.connect(
        **DB_CONFIG,
        password=get_db_password(),
    )


def init_db():
    """Crée la table des notes si elle n'existe pas encore."""

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(200) NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        conn.commit()
    finally:
        conn.close()


# ==========================================================
# FONCTIONS DE GESTION DES NOTES
# ==========================================================

def row_to_dict(row):
    """Transforme une ligne PostgreSQL en dictionnaire JSON."""

    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "created_at": row[3].isoformat() if row[3] else None,
    }


def fetch_all_notes():
    """Renvoie toutes les notes, de la plus récente à la plus ancienne."""

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, title, content, created_at
                FROM notes
                ORDER BY id DESC
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    return [row_to_dict(row) for row in rows]


def insert_note(title, content):
    """Ajoute une note avec une requête SQL paramétrée."""

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO notes (title, content)
                VALUES (%s, %s)
                RETURNING id
                """,
                (title, content),
            )
            note_id = cur.fetchone()[0]

        conn.commit()
        return note_id
    finally:
        conn.close()


# ==========================================================
# ROUTES FLASK
# ==========================================================

@app.route("/health")
def health():
    """Vérifie que l'application Flask fonctionne."""

    return jsonify({"status": "ok"})


@app.route("/", methods=["GET", "POST"])
def index():
    """Affiche les notes et permet d'en ajouter."""

    if request.method == "POST":
        insert_note(
            request.form["title"],
            request.form["content"],
        )
        return redirect(url_for("index"))

    return render_template(
        "index.html",
        notes=fetch_all_notes(),
    )


@app.route("/api/notes", methods=["GET"])
def api_list_notes():
    """Retourne la liste des notes en JSON."""

    return jsonify(fetch_all_notes())


@app.route("/api/notes", methods=["POST"])
def api_create_note():
    """Crée une nouvelle note depuis une requête JSON."""

    data = request.get_json(silent=True) or {}

    if not data.get("title") or not data.get("content"):
        return jsonify({
            "error": "title et content sont obligatoires"
        }), 400

    note_id = insert_note(
        data["title"],
        data["content"],
    )

    return jsonify({"id": note_id}), 201


# ==========================================================
# V1 - CORRECTION DE L'INJECTION SQL
# ==========================================================

@app.route("/api/notes/search")
def api_search_notes():
    """Recherche les notes par titre avec une requête paramétrée."""

    q = request.args.get("q", "")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            query = """
                SELECT id, title, content, created_at
                FROM notes
                WHERE title LIKE %s
            """

            # Le texte utilisateur est traité comme une donnée,
            # jamais comme du code SQL.
            cur.execute(query, (f"%{q}%",))

            rows = cur.fetchall()
    finally:
        conn.close()

    return jsonify([row_to_dict(row) for row in rows])


# ==========================================================
# DÉMARRAGE DE L'APPLICATION
# ==========================================================

if __name__ == "__main__":
    init_db()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5001")),
    )  # nosec B104
