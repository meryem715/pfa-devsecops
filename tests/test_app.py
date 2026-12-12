"""Tests unitaires de l'application (sans base de données, grâce aux mocks)."""

from unittest.mock import patch

import pytest

import app as notes_app


@pytest.fixture
def client():
    """Fournit un client de test Flask (un faux navigateur) à chaque test."""
    notes_app.app.config["TESTING"] = True
    with notes_app.app.test_client() as test_client:
        yield test_client


def test_health_repond_ok(client):
    """La route de santé répond 200 avec {"status": "ok"}."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_creation_refusee_sans_titre(client):
    """L'API refuse (400) une note sans titre, avant même de toucher la base."""
    response = client.post("/api/notes", json={"content": "sans titre"})
    assert response.status_code == 400


@patch("app.insert_note", return_value=42)
def test_creation_note_ok(mock_insert, client):
    """L'API crée une note et renvoie son identifiant (201)."""
    response = client.post("/api/notes", json={"title": "Test", "content": "Contenu"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 42}
    mock_insert.assert_called_once_with("Test", "Contenu")


@patch("app.fetch_all_notes")
def test_liste_notes(mock_fetch, client):
    """L'API renvoie la liste des notes en JSON."""
    mock_fetch.return_value = [
        {"id": 1, "title": "Note 1", "content": "Bonjour", "created_at": None}
    ]
    response = client.get("/api/notes")
    assert response.status_code == 200
    assert response.get_json()[0]["title"] == "Note 1"


@patch("app.fetch_all_notes", return_value=[])
def test_page_accueil(mock_fetch, client):
    """La page web s'affiche, même sans aucune note."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Carnet de notes" in response.get_data(as_text=True)


@patch("app.get_db")
def test_sql_injection_bloquee(mock_get_db, client):
    """V1 : une injection SQL doit être traitée comme du texte."""

    connexion = mock_get_db.return_value

    # Simule le curseur utilisé avec "with conn.cursor() as cur".
    curseur = connexion.cursor.return_value.__enter__.return_value
    curseur.fetchall.return_value = []

    payload = "' OR 1=1 --"

    response = client.get(
        "/api/notes/search",
        query_string={"q": payload}
    )

    assert response.status_code == 200
    assert response.get_json() == []

    # Vérifie que la requête utilise un paramètre SQL.
    curseur.execute.assert_called_once()

    args, kwargs = curseur.execute.call_args

    assert "%s" in args[0]
    assert args[1] == (f"%{payload}%",)


@patch("app.fetch_all_notes")
def test_xss_bloquee(mock_fetch, client):
    """V5 : le JavaScript stocké doit être échappé."""
    payload = '<script>alert("Test XSS V5")</script>'

    mock_fetch.return_value = [
        {
            "id": 1,
            "title": "Test XSS V5",
            "content": payload,
            "created_at": None,
        }
    ]

    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200

    # Le script ne doit pas apparaître comme une balise active.
    assert payload not in html

    # Le contenu doit être échappé.
    assert "&lt;script&gt;" in html
    assert "&lt;/script&gt;" in html