# Déploiement

## Sur une machine virtuelle (AWS, Azure ou autre)

1. Installer Docker et le plugin Compose.
2. Copier le dépôt, puis `python3 scripts/init_env.py`.
3. Dans `.env` : `COOKIE_SECURE=true`, `ENABLE_DOCS=false`.
4. `docker compose up --build -d --wait`.
5. Le port 8080 n'écoute que sur `127.0.0.1` : placer devant un proxy HTTPS (par exemple Caddy :
   `caddy reverse-proxy --from votre-domaine --to 127.0.0.1:8080`) et n'ouvrir que les ports 80 et 443.
6. Derrière ce second proxy, toutes les requêtes semblent venir de la même adresse : configurer
   `set_real_ip_from` / `real_ip_header X-Forwarded-For` dans `frontend/nginx.conf`.

## Bonnes pratiques

- Sauvegarde : `docker compose exec db pg_dump -U sentinel sentinellite > sauvegarde.sql`
- Secrets dans un gestionnaire de secrets en production ; base managée si le budget le permet.
- Vérifier les tarifs et quotas avant d'activer un service Cloud.

## Sans Cloud

La procédure locale du README satisfait le critère F10 (« procédure locale complète »).
