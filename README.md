# SentinelLite (sentinelle = soldat, Lite = légère )

Mini-SIEM (Security Information and Event Management) de démonstration : import de journaux, détection par règles (5 règles) classé par degré de severité, détection d'anomalies (Isolation Forest) et tableau de bord sécurisé. **Toutes les données fournies sont synthétiques.**

## Problématique et objectif de ce projet ce qu'il s'agit d'un probleme tres renconté dans la vie quotidienne.

Lire des journaux à la main est lent et rend difficile la priorisation des incidents. SentinelLite centralise des événements, détecte les comportements suspects, explique chaque alerte et aide l'analyste à la traiter.

## Fonctionnalités

Connexion / déconnexion, import CSV/JSON validé, règles R1 à R5 configurables, tableau de bord, filtres (date, gravité, règle, statut), détail et statut des alertes, export CSV, anomalies ML affichées séparément, gestion des comptes, audit.

## Stack

React + Vite + Tailwind · FastAPI + Pydantic · Pandas · scikit-learn · PostgreSQL + Alembic · Docker Compose · GitHub Actions

![Tableau de bord](docs/screenshots/03-tableau-de-bord.png)

## Démarrage avec Docker

```bash
py scripts/init_env.py        # crée .env avec des secrets aléatoires (Windows : py scripts/init_env.py)
docker compose up --build -d --wait
```

Ouvrir http://localhost:8080. Identifiants : `ADMIN_EMAIL` / `ADMIN_PASSWORD` dans `.env`.
Arrêter : `docker compose down` (ajouter `-v` pour effacer la base).

## Démarrage sans Docker
## Démarrage sans Docker (Windows, invite de commandes)

Prérequis : Python 3.12 ou 3.13, Node.js 22, PostgreSQL 16.

1. Créer l'utilisateur et les bases (dans `psql` en administrateur) :
   ```sql
   CREATE USER sentinel WITH PASSWORD 'MOT_DE_PASSE';
   CREATE DATABASE sentinellite OWNER sentinel;
   CREATE DATABASE sentinellite_test OWNER sentinel;
   ```
2. Depuis la racine du projet, lancer `py scripts\init_env.py`, puis mettre ce mot de passe dans `DATABASE_URL` (fichier `.env`).
3. Démarrer l'API :
   ```bat
   cd backend
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements-dev.txt
   alembic upgrade head
   for /f "usebackq eol=# tokens=1,* delims==" %a in ("..\.env") do @set "%a=%b"
   python -m scripts.create_users
   uvicorn app.main:app --reload
   ```
4. Démarrer l'interface (dans un autre terminal, depuis la racine) :
   ```bat
   cd frontend
   npm ci
   npm run dev
   ```

Interface : http://localhost:5173 · Documentation de l'API : http://localhost:8000/docs

> Sous Linux ou macOS : utiliser `python3` pour créer l'environnement, `source .venv/bin/activate` pour l'activer et `set -a; . ../.env; set +a` pour charger `.env`.

## Démonstration (3 à 5 minutes)

Voir [docs/demonstration.md](docs/demonstration.md).

## Tests

```bash
cd backend && python -m pytest        # nécessite la base sentinellite_test (détruite et recréée par les tests)
```

`TEST_DATABASE_URL` permet de changer l'adresse de la base de test (par défaut : utilisateur `sentinel`, mot de passe `sentinel_dev`, sur localhost). Scénario navigateur : voir l'en-tête de `e2e/test_ui.py`.

## Documentation

- [Architecture et arborescence](docs/architecture.md)
- [Modèle de données et API](docs/modele-de-donnees.md)
- [Règles de détection](docs/regles.md)
- [Data / IA](docs/ml.md)
- [Sécurité](docs/securite.md)
- [Déploiement](docs/deploiement.md)
- [Rapport de tests et conformité au cahier des charges](docs/rapport-de-tests.md)
- [Limites et améliorations](docs/limites.md)
- [Format des journaux](data/FORMAT.md)

```bash
git init && git add . && git status      # vérifier que .env n'apparaît pas
git commit -m "SentinelLite : version initiale"
```
