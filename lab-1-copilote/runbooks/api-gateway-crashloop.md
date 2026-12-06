# Runbook : api-gateway en CrashLoopBackOff

## Symptômes
Les pods api-gateway redémarrent en boucle. Les clients reçoivent des erreurs 502. L'alerte ApiGatewayRestarts se déclenche après 3 redémarrages en 10 minutes.

## Diagnostic
1. Voir la raison du dernier arrêt : kubectl -n lumen describe pod -l app=api-gateway, ligne Last State.
2. Si la raison est OOMKilled, le conteneur dépasse sa limite mémoire (512 Mi par défaut).
3. Vérifier si un déploiement a eu lieu dans l'heure : kubectl -n lumen rollout history deploy/api-gateway.

## Résolution
- Si un déploiement récent est en cause : revenir à la version précédente avec kubectl -n lumen rollout undo deploy/api-gateway.
- Si c'est OOMKilled sans déploiement récent : augmenter la limite mémoire à 768 Mi dans values-prod.yaml, puis redéployer avec la CI. Ne jamais modifier le déploiement à la main en production.

## Escalade
Si le service ne revient pas en 20 minutes, appeler l'équipe Plateforme (astreinte niveau 2).
