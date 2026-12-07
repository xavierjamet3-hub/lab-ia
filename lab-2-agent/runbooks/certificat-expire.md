# Runbook : certificat TLS qui expire

## Symptômes
L'alerte CertificateExpiringSoon se déclenche 14 jours avant l'expiration. En dessous de 7 jours, elle passe en gravité P2.

## Diagnostic
1. Lister les certificats et leur état : kubectl -n lumen get certificate.
2. Lire les événements du certificat en échec : kubectl -n lumen describe certificate api-lumen-tls.
3. Si le message mentionne « rateLimited », Let's Encrypt limite à 5 certificats identiques par semaine.

## Résolution
- Forcer le renouvellement : cmctl renew api-lumen-tls -n lumen.
- En cas de limite Let's Encrypt : ne pas réessayer en boucle (cela prolonge le blocage). Basculer temporairement sur l'émetteur letsencrypt-staging pour tester, puis attendre la fin de la fenêtre d'une semaine, ou utiliser le certificat de secours stocké dans le coffre.

## Escalade
Sous 48 heures avant expiration, prévenir le responsable sécurité.
