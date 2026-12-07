# Runbook : Postgres, trop de connexions

## Symptômes
Les applications renvoient l'erreur « too many connections for role lumen_app ». L'alerte PostgresConnectionsHigh se déclenche au-delà de 90 % de max_connections (200).

## Diagnostic
1. Compter les connexions par état : SELECT state, count(*) FROM pg_stat_activity GROUP BY state;
2. Lister les connexions inactives depuis plus de 10 minutes : SELECT pid, usename, state_change FROM pg_stat_activity WHERE state = 'idle' AND state_change < now() - interval '10 minutes';
3. Vérifier que PgBouncer tourne : kubectl -n lumen get pods -l app=pgbouncer.

## Résolution
- Si PgBouncer est arrêté : le redémarrer, les applications doivent passer par lui et jamais directement par Postgres.
- Terminer les connexions inactives depuis plus de 10 minutes avec pg_terminate_backend(pid), une par une, en notant les pid dans le canal d'incident.

## Escalade
Ne jamais augmenter max_connections sans l'équipe Base de données : appeler l'astreinte DBA.
