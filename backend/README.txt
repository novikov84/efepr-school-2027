Development only. Branch: develop. Production main is unchanged.
Preview: https://novikov.es/efepr-dev/#registration
API: https://novikov.es/efepr-dev/api/registrations
Service: efepr-dev (systemd), loopback port 8011, unprivileged user efepr-dev.
SQLite: /var/lib/efepr-dev/registrations.sqlite3 (outside web root).
Deployment files: /opt/efepr-dev. No automatic deployment from develop configured.
Use fictional data only. No emails, payments, accounts or administrative UI yet.
Before real registration: implement retention/privacy information, off-server backups,
stronger anti-abuse controls and production load testing.
Rollback: stop efepr-dev and remove the /efepr-dev Nginx locations; nginx -t and reload.
Do not merge preview noindex metadata into production.
