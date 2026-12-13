# Règles de détection

Les seuils sont des paramètres de démonstration, modifiables par l'administrateur.

| Règle | Déclenchement | Gravité | Regroupement | Seuils |
|---|---|---|---|---|
| R1 Échecs répétés | au moins 5 échecs pour un compte en 5 min | élevée | compte | `min_failures`, `window_minutes` |
| R2 Plusieurs comptes | une IP échoue sur au moins 3 comptes en 10 min | élevée | IP | `min_accounts`, `window_minutes` |
| R3 Nouveau contexte | connexion réussie depuis une IP inconnue du compte, après 5 connexions | moyenne | compte + IP | `min_history` |
| R4 Activité hors plage | événement avant 7h ou à partir de 20h (UTC) | faible | compte + jour | `start_hour`, `end_hour` |
| R5 Rafale | plus de 30 événements d'une IP en 60 s | moyenne | IP | `max_events`, `window_seconds` |

- Des fenêtres qui se chevauchent forment une seule alerte.
- Relancer l'analyse ne crée pas de doublon et conserve le statut. De nouveaux événements complètent l'alerte existante (son statut ne change pas, même si elle était résolue).
- Modifier un seuil ne supprime pas les alertes déjà créées.
- L'analyse relit tous les événements stockés : adaptée à une démonstration, pas à de gros volumes.
- Une connexion depuis une nouvelle IP n'est signalée qu'à l'endroit où elle apparaît pour la première fois ; importer des journaux plus anciens après coup peut changer ce résultat sans retirer l'ancienne alerte.
