# Architecture

Monolithe modulaire.

```mermaid
flowchart TD
    U[Analyste / Admin] --> W[React + Vite<br/>servi par Nginx]
    W -->|/api| A[FastAPI<br/>auth, validation]
    A --> I[Import CSV/JSON]
    A --> R[Moteur de règles<br/>Pandas]
    A --> M[Isolation Forest]
    I --> DB[(PostgreSQL)]
    R --> DB
    M --> DB
    DB --> D[Dashboard / Export CSV]
```

## Arborescence finale

```text
sentinellite/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── alembic/
│   │   ├── versions/
│   │   │   ├── 0001_schema_initial.py
│   │   │   └── 0002_regles_par_defaut.py
│   │   ├── env.py
│   │   └── script.py.mako
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── alerts.py
│   │   │   ├── analysis.py
│   │   │   ├── audit.py
│   │   │   ├── auth.py
│   │   │   ├── deps.py
│   │   │   ├── events.py
│   │   │   ├── exports.py
│   │   │   ├── rules.py
│   │   │   ├── stats.py
│   │   │   └── users.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── ratelimit.py
│   │   │   └── security.py
│   │   ├── ml/
│   │   │   ├── __init__.py
│   │   │   └── anomaly.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── alert.py
│   │   │   ├── audit_log.py
│   │   │   ├── event.py
│   │   │   ├── model_run.py
│   │   │   ├── rule.py
│   │   │   └── user.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── alert.py
│   │   │   ├── auth.py
│   │   │   └── event.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── alerts.py
│   │   │   ├── audit.py
│   │   │   ├── importer.py
│   │   │   ├── ml.py
│   │   │   └── rules_engine.py
│   │   ├── __init__.py
│   │   └── main.py
│   ├── scripts/
│   │   ├── __init__.py
│   │   ├── create_users.py
│   │   ├── evaluate_model.py
│   │   └── select_threshold.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_alerts_api.py
│   │   ├── test_auth.py
│   │   ├── test_data.py
│   │   ├── test_import.py
│   │   ├── test_ml.py
│   │   ├── test_rules.py
│   │   └── test_security.py
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── entrypoint.sh
│   ├── pytest.ini
│   ├── requirements-dev.txt
│   └── requirements.txt
├── data/
│   ├── FORMAT.md
│   ├── eval_logs_labeled.csv
│   ├── generate_logs.py
│   ├── invalid_logs.csv
│   ├── reference_normal.csv
│   ├── sample_logs.csv
│   └── sample_logs.json
├── docs/
│   ├── screenshots/
│   │   ├── 01-connexion.png
│   │   ├── 02-import.png
│   │   ├── 03-tableau-de-bord.png
│   │   ├── 04-alertes-elevees.png
│   │   ├── 05-detail-alerte.png
│   │   ├── 06-anomalies.png
│   │   └── 07-administration.png
│   ├── architecture.md
│   ├── demonstration.md
│   ├── deploiement.md
│   ├── limites.md
│   ├── ml-metrics.json
│   ├── ml.md
│   ├── modele-de-donnees.md
│   ├── rapport-de-tests.md
│   ├── regles.md
│   └── securite.md
├── e2e/
│   └── test_ui.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── BarChart.jsx
│   │   │   ├── Layout.jsx
│   │   │   └── ui.jsx
│   │   ├── pages/
│   │   │   ├── Admin.jsx
│   │   │   ├── AlertDetail.jsx
│   │   │   ├── Alerts.jsx
│   │   │   ├── Anomalies.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Events.jsx
│   │   │   └── Login.jsx
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   └── useApi.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── index.html
│   ├── nginx.conf
│   ├── package-lock.json
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   └── init_env.py
├── .dockerignore
├── .env.example
├── .gitattributes
├── .gitignore
├── README.md
└── docker-compose.yml
```
