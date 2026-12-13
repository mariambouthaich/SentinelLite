# Data / IA : détection d'anomalies

## Méthode

- Modèle : Isolation Forest (`n_estimators=200`, `max_samples=256`, `random_state=42`).
- Unité : fenêtre de 10 minutes par compte et adresse IP.
- Caractéristiques : `events`, `failures`, `user_failures`, `ip_failures`, `ip_events`, `hour`.
- Entraînement : `reference_normal.csv` (activité normale, septembre 2026).
- Seuil : quantile 97 % des scores d'entraînement, choisi sur des jeux de validation séparés (`python -m scripts.select_threshold`). Avec 98 % ou 99 %, le modèle ne détectait rien sur la validation.
- Test : `eval_logs_labeled.csv` (novembre 2026), jamais utilisé pour choisir le seuil.
- Reproduire : `cd backend && python -m scripts.evaluate_model` (écrit `ml-metrics.json`).

## Résultats (443 fenêtres, dont 10 suspectes)

| Méthode | Précision | Rappel | F1 | VP | FP | FN |
|---|---|---|---|---|---|---|
| Isolation Forest | 35% | 70% | 47% | 7 | 13 | 3 |
| Règles | 100% | 100% | 100% | 10 | 0 | 0 |

| Scénario | Fenêtres | Trouvées par le modèle | Trouvées par les règles |
|---|---|---|---|
| brute_force | 1 | 1 | 1 |
| burst | 1 | 0 | 1 |
| new_context | 1 | 0 | 1 |
| off_hours | 1 | 0 | 1 |
| password_spraying | 6 | 6 | 6 |

## Analyse

- Le modèle trouve la force brute et le password spraying, mais manque la rafale, le nouveau contexte et l'activité de nuit.
- Ses faux positifs sont surtout des journées ordinaires avec une erreur de saisie : rare ne veut pas dire malveillant.
- Aucune caractéristique ne décrit une « IP nouvelle », donc le modèle ne peut pas reconnaître ce contexte.
- Isolation Forest distingue mal les valeurs qui sortent de l'intervalle vu à l'entraînement (une rafale de 45 événements ressemble à 3).
- Les règles obtiennent 100 % parce que les scénarios synthétiques ont été écrits pour elles. Ce n'est pas une mesure de performance réelle.
- Peu de fenêtres suspectes : les pourcentages sont très sensibles à une seule erreur.

Pistes : caractéristique « IP jamais vue », transformation logarithmique ou standardisation des volumes, comparaison avec un autre modèle, jeu de données public.
