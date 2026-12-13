# Format des journaux

Fichiers `.csv` (UTF-8, ligne d'en-tête) ou `.json` (tableau d'objets).

| Champ | Obligatoire | Format |
|---|---|---|
| `timestamp` | oui | ISO 8601 avec fuseau, ex. `2026-10-24T09:32:00Z` |
| `source_ip` | oui | IPv4 ou IPv6 valide |
| `username` | oui | 1 à 64 caractères : lettres, chiffres, `. _ - @` |
| `event_type` | oui | `login_success`, `login_failed`, `logout`, `file_access`, `password_change` |
| `status` | oui | `success` ou `failure` |
| `source` | non | nom de la source (défaut : `import`) |

Les champs supplémentaires sont conservés dans la colonne `metadata`.

## Fichiers fournis (tous synthétiques)

- `sample_logs.csv` / `.json` : jeu de démonstration (5 jours, un scénario suspect par règle).
- `invalid_logs.csv` : lignes invalides et doublon, pour tester l'import.
- `reference_normal.csv` : activité normale servant à entraîner Isolation Forest.
- `eval_logs_labeled.csv` : autre période, avec la colonne `label`, pour évaluer le modèle.

Régénérer : `python data/generate_logs.py`
