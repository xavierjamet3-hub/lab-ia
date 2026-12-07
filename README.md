# 🧪 Lab IA

Mon atelier pour apprendre l'IA en pratiquant : les labs de ma formation et mes essais libres.
Le parcours complet (blocs, labs, compléments) est dans mon QG : `apprendre/09-ia-engineer-platform.md`.

## Les labs
| Lab | Dossier | Ce que je construis | Statut |
|---|---|---|---|
| 1 | [lab-1-copilote](lab-1-copilote/) | Le copilote d'astreinte : tokens, appels, JSON, cache, RAG sur les runbooks, évaluation | ✅ fait le 05/12/2026 |
| 2 | [lab-2-agent](lab-2-agent/) | L'agent d'astreinte : serveur MCP en lecture seule, boucle bornée, validation humaine, évaluation et injection | ☐ prêt à démarrer |
| 3 | — | Héberger un modèle (Ollama, Kubernetes) | ☐ plus tard |
| 4 | — | La plateforme (passerelle, traces, SLO) | ☐ plus tard |

## Les essais
Un sous-dossier par idée dans [essais](essais/), sans pression : on teste, on découvre.

## Mon projet IA en production
[basket-tracker](https://github.com/xavierjamet3-hub/basket-tracker) : mon app de basket, avec la note rapide analysée par Claude. Elle garde son propre dépôt (déploiement Vercel).

## Les règles
- **La clé API** : dans `.env` (copié depuis `.env.example`) ou dans le terminal, **jamais dans le code ni dans Git**.
- **Une limite de dépense** basse dans la console Anthropic (par exemple 10 $ par mois).
- **Pas de données personnelles** (santé, famille) envoyées à l'API dans les essais.
- **Python** : un environnement par lab (`python3 -m venv .venv`).
