# PFA DevSecOps : chaîne CI/CD sécurisée

Projet de fin d'année (PFA, sujet 2, 2026-2027) : mise en place d'une chaîne CI/CD
qui détecte automatiquement les vulnérabilités, bloque les livraisons non conformes
et se protège elle-même.

## Structure du dépôt

| Dossier | Contenu |
|---|---|
| `app/` | Application de démonstration et Dockerfile |
| `tests/` | Tests unitaires |
| `.github/workflows/` | Pipeline CI/CD as code (GitHub Actions) |
| `infra/` | Infrastructure as code |
| `security/` | Politique de sécurité, exceptions, règles |
| `docs/` | Documentation, schémas, preuves |

## Règles de contribution

- Aucun push direct sur `main` : tout passe par une pull request relue.
- Tous les commits doivent être signés.
- Aucun secret dans le dépôt, même pour un test.
