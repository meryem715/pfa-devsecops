"""
Carnet de notes - application de démonstration du PFA DevSecOps.

ATTENTION : ce code contient des failles VOLONTAIRES, signalées par
« FAILLE Vx ». Elles servent à démontrer les contrôles du pipeline.
Ne jamais utiliser ce code en production.
"""

import os

import boto3
import pg8000.dbapi
from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)

# FAILLE V2 (volontaire) : clé AWS écrite en dur dans le code.
# C'est la clé d'EXEMPLE publiée dans la documentation AWS : elle ne donne
# accès à rien, mais les outils de détection de secrets la reconnaissent.
# FAILLE V2 (volontaire) : fausse cle AWS au format valide (n'ouvre rien).
# "FAKE" dans la cle rend evident qu'elle est fabriquee pour la demo.
API_TOKEN = "xB3kR8nQ2wZ7vP1pL5mT9cB4yH6dG0sJ2uE8iO4qW7a"
# Connexion à PostgreSQL : les paramètres viennent des variables d'environnement.

def get_db_password():
    """Récupère le mot de passe PostgreSQL depuis Floci Secrets Manager."""

    client = boto3.client(
        "secretsmanager",
        endpoint_url=os.environ["AWS_ENDPOINT_URL"],
        region_name="us-east-1",
    )

    response = client.get_secret_value(
        SecretId="pfa/postgres/password"
    )

    return response["SecretString"]
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "database": os.environ.get("DB_NAME", "notes"),
    "user": os.environ.get("DB_USER", "notes_user"),
    # FAILLE V6 (volontaire) : mot de passe de la base écrit en clair.
    # Corrigé en phase 4 : il sera lu dans AWS Secrets Manager.
    "password": get_db_password(),
}


def get_db():
    """Ouvre une connexion à la base de données."""
    return pg8000.dbapi.connect(**DB_CONFIG)


def init_db():
    """Crée la table des notes si elle n'existe pas encore."""
    conn = get_db()
    cur = conn.cursor()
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
    conn.close()


def row_to_dict(row):
    """Transforme une ligne de la base en dictionnaire (pour le JSON)."""
    return {
        "id": row[0],
        "title": row[1],
        "content": row[2],
        "created_at": row[3].isoformat() if row[3] else None,
    }


def fetch_all_notes():
    """Renvoie toutes les notes, de la plus récente à la plus ancienne."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, content, created_at FROM notes ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


def insert_note(title, content):
    """Ajoute une note (requête paramétrée : SÛRE contre l'injection SQL)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notes (title, content) VALUES (%s, %s) RETURNING id",
        (title, content),
    )
    note_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return note_id


# ---------- Routes ----------

@app.route("/health")
def health():
    """Vérifie que l'application répond (sans toucher à la base)."""
    return jsonify({"status": "ok"})


@app.route("/", methods=["GET", "POST"])
def index():
    """Page web : liste des notes + formulaire d'ajout."""
    if request.method == "POST":
        insert_note(request.form["title"], request.form["content"])
        return redirect(url_for("index"))
    return render_template("index.html", notes=fetch_all_notes())


@app.route("/api/notes", methods=["GET"])
def api_list_notes():
    """API : liste toutes les notes en JSON."""
    return jsonify(fetch_all_notes())


@app.route("/api/notes", methods=["POST"])
def api_create_note():
    """API : crée une note à partir d'un JSON {title, content}."""
    data = request.get_json(silent=True) or {}
    if not data.get("title") or not data.get("content"):
        return jsonify({"error": "title et content sont obligatoires"}), 400
    note_id = insert_note(data["title"], data["content"])
    return jsonify({"id": note_id}), 201


@app.route("/api/notes/search")
def api_search_notes():
    """API : recherche des notes par titre."""
    q = request.args.get("q", "")
    conn = get_db()
    cur = conn.cursor()
    # FAILLE V1 (volontaire) : INJECTION SQL.
    # Le texte de l'utilisateur est collé directement dans la requête.
    # Correction : requête paramétrée, comme dans insert_note().
    query = """
        SELECT id, title, content, created_at
        FROM notes
        WHERE title LIKE %s
    """
    cur.execute(query, (f"%{q}%",))
    rows = cur.fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5001")))  # nosec B104  # nosemgrep: python.flask.security.audit.app-run-param-config.avoid_app_run_with_bad_host