# Scénario de démonstration

1. Présenter le problème et l'architecture (30 s).
2. Se connecter avec le compte administrateur.
3. **Scénario normal** : importer les 100 premières lignes de `data/sample_logs.csv` (avec l'en-tête), lancer l'analyse : aucune alerte.
4. **Scénario suspect** : importer `data/sample_logs.csv` en entier, relancer l'analyse : 5 alertes, une par règle (les lignes déjà importées sont comptées comme doublons).
5. Ouvrir l'alerte R1, lire les événements qui l'ont déclenchée.
6. Filtrer la gravité « Élevée », marquer une alerte « Résolue », exporter le CSV.
7. Page Anomalies : lancer le modèle, comparer avec les règles et commenter les faux positifs.
8. Page Administration : audit et seuils des règles.
9. Montrer les tests et le fichier CI, puis conclure sur les limites.

![Alertes](screenshots/04-alertes-elevees.png)
![Détail](screenshots/05-detail-alerte.png)
![Anomalies](screenshots/06-anomalies.png)
