# Modèle de données

```mermaid
erDiagram
    users ||--o{ audit_logs : "auteur"
    rules ||--o{ alerts : "produit"
    alerts ||--o{ alert_events : ""
    events ||--o{ alert_events : ""
    model_runs ||--o{ anomaly_scores : ""
    users { int id PK
            string email
            string password_hash
            string role
            int token_version
            datetime created_at }
    events { int id PK
             datetime timestamp
             string source_ip
             string username
             string event_type
             string status
             string source
             json metadata
             string fingerprint "unique" }
    alerts { int id PK
             string rule_id FK
             string group_key
             string severity
             string reason
             string status
             datetime occurred_at
             datetime created_at }
    rules { string id PK
            string name
            string description
            string severity
            bool enabled
            json threshold_config }
    audit_logs { int id PK
                 int user_id FK
                 string action
                 string target_type
                 string target_id
                 datetime timestamp }
    model_runs { int id PK
                 string model_name
                 string dataset_version
                 json metrics
                 datetime created_at }
    anomaly_scores { int id PK
                     int run_id FK
                     datetime window_start
                     string username
                     string source_ip
                     float score
                     json features
                     json matched_rules }
```

Ajouts par rapport au guide : `alert_events` (relie une alerte à son groupe d'événements), `anomaly_scores` (résultats ML séparés des règles), `events.fingerprint` (doublons), `users.token_version` (révocation à la déconnexion).

## API

| Méthode | Endpoint | Accès |
|---|---|---|
| POST | `/auth/login` | public (limité) |
| POST | `/auth/logout` | connecté |
| GET | `/me` | connecté |
| GET, POST | `/users` | admin |
| POST | `/events/import` | connecté |
| GET | `/events` | connecté |
| GET | `/alerts`, `/alerts/{id}` | connecté |
| PATCH | `/alerts/{id}` | connecté |
| GET | `/rules` | connecté |
| PATCH | `/rules/{id}` | admin |
| GET | `/stats/overview` | connecté |
| POST | `/analysis/run?ml=true` | connecté |
| GET | `/analysis/anomalies` | connecté |
| GET | `/exports/alerts.csv` | connecté |
| GET | `/audit` | admin |
| GET | `/health` | public |

Derrière Nginx, ces routes sont préfixées par `/api`.
