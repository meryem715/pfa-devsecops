# Mesures du pipeline : comparaison avant / après DevSecOps

## Référence "AVANT" (phase 1, pipeline sans sécurité)

Date : 2026-12-07

| Mesure | Valeur |
|---|---|
| Durée du job test-and-lint | 13 s |
| Durée du job build-image | 21 s |
| Nombre de contrôles de sécurité | 0 |
| Vulnérabilités détectées | 0 (aucun scanner) |
| Vulnérabilités réellement présentes | 6 (V1 à V6) |
| État du pipeline | Vert |

Constat : le pipeline passe au vert alors que 6 failles sont présentes.
Un pipeline CI classique vérifie le fonctionnement, pas la sécurité.

## Référence "APRÈS" (à compléter en phase 6)

(Les scanners de sécurité seront ajoutés des phases 2 à 5.)
## Phase 3 - Durcissement du conteneur (avant / apres)

Scan de l'image Docker avec Trivy (trivy image, severites HIGH/CRITICAL).

| Metrique | Avant (complete) | Apres (slim durcie) |
|---|---|---|
| Image de base | python:3.12 | python:3.12-slim |
| Taille | 425 Mo | 50 Mo |
| Utilisateur | root | appuser (non-root) |
| CVE OS CRITICAL | 6 | 0 |
| CVE OS HIGH | 482 | 56 |
| Paquets OS | plusieurs centaines | 87 |
| CVE dependances Python | 7 | 7 (inchange) |

Gains : image ~8x plus petite, zero CVE CRITICAL, ~88% de CVE HIGH en moins,
execution sans privilege root. Les 7 CVE Python (memes dependances) seront
corrigees a l'etape de remediation.
