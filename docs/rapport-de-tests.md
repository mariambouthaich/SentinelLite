# Rapport de tests et conformité

Exécuté le 12/12/2026 sous Linux avec Python 3.13, Node 22 et PostgreSQL 16.

## Résultats

| Vérification | Résultat |
|---|---|
| Tests automatisés backend (données, règles, API, autorisations, ML, sécurité) | 49 réussis |
| Migrations : montée, descente, remontée, `alembic check` | réussi |
| Construction de l'interface (`npm run build`) | réussie |
| Scénario navigateur avec le serveur de développement Vite | réussi |
| Scénario navigateur avec Nginx + `entrypoint.sh` (dépendances de production seules) | réussi |
| Installation depuis le zip extrait dans un dossier vide (dépendances réinstallées, 49 tests, build, scénario navigateur) | réussi |
| Scénario normal (100 premières lignes) | 0 alerte |
| `docker compose config` | valide |
| `pip-audit`, `npm audit` | aucune vulnérabilité connue à cette date |

## Non vérifié

- **Construction et exécution des images Docker** : le téléchargement des images de base était bloqué dans l'environnement de test. À faire : `docker compose up --build -d --wait`.
- **Workflow GitHub Actions** : il ne s'exécute qu'après publication sur GitHub (son job `docker` couvrira le point précédent).
- Déploiement Cloud réel, HTTPS, Windows et macOS.

## Conformité aux fonctionnalités (§3.1)

| ID | Fonctionnalité | Preuve |
|---|---|---|
| F01 | Connexion / déconnexion | `test_auth.py`, scénario navigateur |
| F02 | Import CSV/JSON | `test_import.py` |
| F03 | Stockage | `test_import.py` |
| F04 | Détection par règles | `test_rules.py`, `test_alerts_api.py` |
| F05 | Dashboard | scénario navigateur (374 événements, 5 alertes) |
| F06 | Filtres date, gravité, type, statut | `test_alerts_api.py` |
| F07 | Détail et statut | `test_alerts_api.py`, scénario navigateur |
| F08 | Export CSV | `test_alerts_api.py`, scénario navigateur |
| F09 | Anomalies ML séparées et évaluées | `test_ml.py`, `ml.md` |
| F10 | Déploiement | procédure locale complète ; aucune démonstration en ligne |

## Planning (§12)

| Semaine | Livrable | État |
|---|---|---|
| 1 | README + CSV | fait |
| 2 | API et tests | fait |
| 3 | Moteur de règles testé | fait |
| 4 | MVP utilisable en local | fait |
| 5 | Analyse documentée et tests | fait |
| 6 | Docker, CI, README, captures | fait, Docker et CI à exécuter ; vidéo à enregistrer |
