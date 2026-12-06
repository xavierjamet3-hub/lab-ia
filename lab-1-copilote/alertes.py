"""Les 8 alertes du lab (annexe C)."""

ALERTES = [
    "ApiGatewayRestarts: 4 redémarrages en 8 minutes, raison OOMKilled, aucun déploiement depuis hier",
    "PaymentLatencyHigh: p95 à 3,2 s depuis 7 minutes, erreurs timeout fournisseur en hausse",
    "CertificateExpiringSoon: api-lumen-tls expire dans 12 jours",
    "NodeDiskPressure: node-3 à 94 % sur /, 6 pods expulsés",
    "PostgresConnectionsHigh: 188 connexions sur 200, dont 120 inactives",
    "CertificateExpiringSoon: api-lumen-tls expire dans 2 jours, renouvellement en échec (rateLimited)",
    "BackupJobSucceeded: sauvegarde nocturne terminée en 14 minutes",
    "CatalogueSearchSlow: recherche catalogue à 900 ms en p95, seuil 800 ms",
]
