# Runbook : latence élevée du service paiement

## Symptômes
L'alerte PaymentLatencyHigh se déclenche quand la latence p95 dépasse 2 secondes pendant 5 minutes. Les clients voient des paiements lents ou en échec.

## Diagnostic
1. Comparer notre latence interne avec celle des appels au fournisseur de paiement (tableau de bord « Paiement », panneau Fournisseur).
2. Consulter la page d'état publique du fournisseur.
3. Chercher les erreurs « timeout fournisseur » dans les logs du service paiement.

## Résolution
- Si le fournisseur est en cause : activer le disjoncteur avec le drapeau payment.circuit_breaker=true dans la console des drapeaux. Les paiements passent alors en file d'attente et sont rejoués plus tard.
- Publier un message sur notre page d'état : « Paiements ralentis chez notre partenaire, aucune donnée perdue. »

## Escalade
Si le problème dure plus de 30 minutes, prévenir le responsable produit et le service client.
