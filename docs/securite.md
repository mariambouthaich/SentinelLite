# Sécurité (§10 du guide)

| Risque | Mesure en place |
|---|---|
| Accès non autorisé | Authentification sur chaque route privée (testé sur tout le schéma OpenAPI), rôles côté serveur |
| Mots de passe | bcrypt, 10 à 72 caractères, message d'erreur identique pour compte inconnu |
| Jetons | JWT signé 60 min, cookie HttpOnly + SameSite=Strict, en-tête anti-CSRF, révocation à la déconnexion |
| Secrets | variables d'environnement, `.env` exclu de Git et de l'image Docker |
| Import malveillant | 5 Mo, 50 000 lignes, extension, UTF-8, validation de chaque champ |
| Injection | ORM SQLAlchemy (requêtes paramétrées), React échappe l'affichage, export CSV protégé contre les formules |
| Fuite dans les journaux | ni mot de passe ni jeton dans l'audit ; les erreurs de validation ne renvoient pas la saisie |
| Abus de l'API | 5 échecs de connexion par minute (IP + e-mail), pagination, limite Nginx de 20 requêtes/s |
| Transport | **HTTPS à configurer au déploiement**, puis `COOKIE_SECURE=true` |
| Cloud | PostgreSQL sans port publié, API exécutée sans privilège root |
| Dépendances | versions figées, `pip-audit` et `npm audit` dans la CI |

## Points à connaître

- La limite de connexion est en mémoire : valable pour un seul processus API, remise à zéro au redémarrage.
- La déconnexion révoque toutes les sessions du compte.
- Il n'y a pas de changement de mot de passe ni de désactivation de compte dans l'interface.
- L'image Nginx officielle démarre son processus maître en root.
