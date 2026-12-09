# Politique de sécurité — PFA DevSecOps

Ce document décrit les contrôles de sécurité intégrés à la chaîne CI/CD,
leur fonctionnement et la gestion des exceptions.

## 1. Principe directeur : la défense en profondeur

Aucun outil ne détecte toutes les failles. On superpose donc plusieurs
contrôles, à plusieurs niveaux : une faille qui échappe à l'un est
rattrapée par un autre.

## 2. Les trois barrières de détection des secrets

| Barrière | Outil | Où / Quand |
|---|---|---|
| 1 | Hook pre-commit (Gitleaks) | Poste du développeur, avant le commit |
| 2 | GitHub Push Protection | Serveur GitHub, au push |
| 3 | Job `secrets-scan` (Gitleaks) | Pipeline CI, sur la Pull Request |

Objectif : intercepter un secret le plus tôt possible, idéalement avant
qu'il entre dans l'historique Git.

## 3. Les contrôles du pipeline

| Type | Outil | Cible | Job |
|---|---|---|---|
| Scan de secrets | Gitleaks | secrets en dur | `secrets-scan` |
| SAST | Bandit + Semgrep | code source Python | `sast` |
| SCA | Trivy | dépendances tierces | `sca` |

- **SAST** (Static Application Security Testing) : analyse le code sans l'exécuter.
- **SCA** (Software Composition Analysis) : analyse les dépendances (CVE connues).

## 4. Mode audit

Tous les contrôles tournent actuellement en **mode audit**
(`continue-on-error: true`) : ils signalent les problèmes sans bloquer le
pipeline. Ce choix évite de bloquer le binôme pendant la mise en place.
Ils pourront passer en **mode bloquant** une fois les failles corrigées.

## 5. Gestion des faux positifs et exceptions

Une alerte n'est jamais ignorée sans justification écrite. Pour chacune :
- **vrai positif** -> correction ;
- **faux positif / risque accepté** -> neutralisation documentée.

| Outil | Mécanisme d'exception |
|---|---|
| Bandit | commentaire `# nosec <CODE>` |
| Semgrep | commentaire `# nosemgrep: <regle>` |
| Gitleaks | fichier `.gitleaksignore` |
| Trivy | fichier `.trivyignore` |

### Exception en vigueur
- **Bandit B104 / Semgrep avoid_app_run_with_bad_host** (ecoute sur
  `0.0.0.0`, `app/app.py`) : risque accepte. L'ecoute sur toutes les
  interfaces est requise pour un conteneur Docker ; l'exposition reste
  limitee a `127.0.0.1` via `docker-compose.yml`.

cat > docs/securite.md <<'EOF'
# Politique de sécurité — PFA DevSecOps

Ce document décrit les contrôles de sécurité intégrés à la chaîne CI/CD,
leur fonctionnement et la gestion des exceptions.

## 1. Principe directeur : la défense en profondeur

Aucun outil ne détecte toutes les failles. On superpose donc plusieurs
contrôles, à plusieurs niveaux : une faille qui échappe à l'un est
rattrapée par un autre.

## 2. Les trois barrières de détection des secrets

| Barrière | Outil | Où / Quand |
|---|---|---|
| 1 | Hook pre-commit (Gitleaks) | Poste du développeur, avant le commit |
| 2 | GitHub Push Protection | Serveur GitHub, au push |
| 3 | Job `secrets-scan` (Gitleaks) | Pipeline CI, sur la Pull Request |

Objectif : intercepter un secret le plus tôt possible, idéalement avant
qu'il entre dans l'historique Git.

## 3. Les contrôles du pipeline

| Type | Outil | Cible | Job |
|---|---|---|---|
| Scan de secrets | Gitleaks | secrets en dur | `secrets-scan` |
| SAST | Bandit + Semgrep | code source Python | `sast` |
| SCA | Trivy | dépendances tierces | `sca` |

- **SAST** (Static Application Security Testing) : analyse le code sans l'exécuter.
- **SCA** (Software Composition Analysis) : analyse les dépendances (CVE connues).

## 4. Mode audit

Tous les contrôles tournent actuellement en **mode audit**
(`continue-on-error: true`) : ils signalent les problèmes sans bloquer le
pipeline. Ce choix évite de bloquer le binôme pendant la mise en place.
Ils pourront passer en **mode bloquant** une fois les failles corrigées.

## 5. Gestion des faux positifs et exceptions

Une alerte n'est jamais ignorée sans justification écrite. Pour chacune :
- **vrai positif** -> correction ;
- **faux positif / risque accepté** -> neutralisation documentée.

| Outil | Mécanisme d'exception |
|---|---|
| Bandit | commentaire `# nosec <CODE>` |
| Semgrep | commentaire `# nosemgrep: <regle>` |
| Gitleaks | fichier `.gitleaksignore` |
| Trivy | fichier `.trivyignore` |

### Exception en vigueur
- **Bandit B104 / Semgrep avoid_app_run_with_bad_host** (ecoute sur
  `0.0.0.0`, `app/app.py`) : risque accepte. L'ecoute sur toutes les
  interfaces est requise pour un conteneur Docker ; l'exposition reste
  limitee a `127.0.0.1` via `docker-compose.yml`.

## 6. Regle d'or sur les secrets

Aucun secret reel ne doit figurer dans le depot, meme pour un test : il
resterait dans l'historique Git. Les secrets des demonstrations sont
fabriques et ne donnent acces a rien.
