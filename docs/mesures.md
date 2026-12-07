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