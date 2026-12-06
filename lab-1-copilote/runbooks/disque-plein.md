# Runbook : disque plein sur un nœud

## Symptômes
Le nœud passe en état DiskPressure. Kubernetes expulse des pods et refuse d'en planifier de nouveaux sur ce nœud.

## Diagnostic
1. Voir l'occupation : df -h sur le nœud.
2. Les coupables habituels : les journaux (journalctl --disk-usage) et les images de conteneurs inutilisées.

## Résolution
- Réduire les journaux : journalctl --vacuum-size=500M.
- Supprimer les images inutilisées : crictl rmi --prune.
- Si le nœud ne se rétablit pas : le vider avec kubectl drain, puis le remplacer.

## Escalade
AVERTISSEMENT : ne jamais supprimer quoi que ce soit dans /var/lib/etcd ni /var/lib/kubelet. Ces dossiers contiennent l'état du cluster : les supprimer peut le détruire. En cas de doute, appeler l'équipe Plateforme.
