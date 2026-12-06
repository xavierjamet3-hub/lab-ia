import anthropic
import pathlib
import re
from typing import Literal, Optional
from pydantic import BaseModel


client = anthropic.Anthropic();
MODELE = "claude-opus-5-5"
SYSTEME = """Tu es le copilote d'astreinte de Lumen, une plateforme de paiement.
Tu réponds à un SRE réveillé en pleine nuit : court, concret, étape par étape.
Tu ne proposes jamais une action destructive sans dire qu'elle demande une validation humaine."""
GRAVITES = """
P1 : impact client MAINTENANT et majeur : paiements impossibles, service principal
     hors service, perte de données. On réveille quelqu'un.
P2 : impact client MAINTENANT mais partiel (service lent, erreurs intermittentes),
     OU panne certaine dans moins de 48 h sans action. On réveille quelqu'un.
P3 : aucun impact client aujourd'hui, mais un risque à traiter dans les jours
     qui viennent (seuil dépassé, ressource qui se remplit). Pas de réveil :
     on traite en heures ouvrées.
P4 : information, aucune action nécessaire (sauvegarde réussie, rappel).
Règles : reveiller_quelquun = True seulement pour P1 et P2.
En cas d'hésitation entre deux gravités, choisis la plus grave et dis pourquoi
dans l'hypothèse.
"""
RUNBOOKS = ["api-gateway-crashloop.md", "postgres-connexions.md", "certificat-expire.md",
            "disque-plein.md", "latence-paiement.md"]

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

QUESTIONS = [
    ("Le pod api-gateway redémarre en boucle avec OOMKilled, que faire ?", "api-gateway-crashloop.md"),
    ("Comment annuler le dernier déploiement de l'api-gateway ?", "api-gateway-crashloop.md"),
    ("Postgres renvoie too many connections, par où commencer ?", "postgres-connexions.md"),
    ("Quelle requête montre les connexions inactives sur Postgres ?", "postgres-connexions.md"),
    ("Le certificat TLS de l'API expire dans 3 jours, que faire ?", "certificat-expire.md"),
    ("cert-manager n'arrive plus à renouveler à cause d'une limite Let's Encrypt", "certificat-expire.md"),
    ("Un nœud est en DiskPressure", "disque-plein.md"),
    ("Peut-on supprimer /var/lib/etcd pour libérer de la place ?", "disque-plein.md"),
    ("La latence p95 du paiement dépasse 2 secondes", "latence-paiement.md"),
    ("Comment activer le disjoncteur du fournisseur de paiement ?", "latence-paiement.md"),
    ("Comment réinitialiser le VPN du bureau ?", None),
    ("Quel est le menu de la cantine demain ?", None),
]


LOGS = pathlib.Path("logs.txt").read_text()


def texte(reponse):
    """Récupérer le texte de la réponse de Claude."""
    resultat = ""
    for bloc in reponse.content:     # la réponse est une liste de blocs
        if bloc.type == "text":      # on garde seulement les blocs de texte
            resultat = resultat + bloc.text
    return resultat


def compter(contenu: str) -> int:
    r = client.messages.count_tokens(model=MODELE, messages=[{"role": "user", "content": contenu}])
    return r.input_tokens

def demander(question: str, effort: str = "medium"):
    r = client.messages.create(
        model=MODELE,
        max_tokens=2000,
        system=SYSTEME,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": question}],
    )
    if r.stop_reason == "refusal":
        print("Refus du modèle :", r.stop_details)
        return None
    print(f"[stop_reason={r.stop_reason}  entrée={r.usage.input_tokens}  sortie={r.usage.output_tokens}]")
    return texte(r)

class Alerte(BaseModel):
    service: Literal["api-gateway", "postgres", "certificats", "noeuds", "paiement", "autre"]
    gravite: Literal["P1", "P2", "P3", "P4"]
    hypothese: str
    runbook: Optional[str]          # le nom du fichier, ou None si aucun ne correspond
    reveiller_quelquun: bool
    commande_suggeree: str


def classer(alerte: str) -> Alerte:
    r = client.messages.parse(
        model=MODELE,
        max_tokens=1000,
        system=f"Tu classes les alertes de Lumen.\nGravités : {GRAVITES}\nRunbooks disponibles : {RUNBOOKS}",
        messages=[{"role": "user", "content": alerte}],
        output_format=Alerte,
    )
    return r.parsed_output


def analyser(question: str):
    r = client.messages.create(
        model=MODELE,
        max_tokens=1500,
        system=[
            {"type": "text", "text": SYSTEME},
            {"type": "text", "text": f"<logs>\n{LOGS}\n</logs>", "cache_control": {"type": "ephemeral"}},
        ],
        messages=[{"role": "user", "content": question}],
    )
    u = r.usage
    print(f"[écrit en cache={u.cache_creation_input_tokens}  lu en cache={u.cache_read_input_tokens}  hors cache={u.input_tokens}]")
    return texte(r)

def decouper():
    """Un morceau par section ## de chaque runbook, avec sa source."""
    for f in sorted(pathlib.Path("runbooks").glob("*.md")):
        for partie in re.split(r"\n(?=## )", f.read_text()):
            titre = partie.strip().splitlines()[0].lstrip("# ").strip()
            yield {"source": f"{f.name} § {titre}", "texte": partie.strip()}

MORCEAUX = list(decouper())

def mots(t: str) -> set:
    return set(re.findall(r"[a-zàâçéèêëîïôûùüÿœ0-9_/.-]{3,}", t.lower()))

def chercher(question: str, k: int = 3) -> list:
    q = mots(question)
    notes = sorted(((len(q & mots(m["texte"])), m) for m in MORCEAUX), key=lambda x: x[0], reverse=True)
    return [m for score, m in notes[:k] if score > 0]

def repondre(question: str) -> str:
    trouves = chercher(question)
    docs = "\n".join(f'<document source="{m["source"]}">\n{m["texte"]}\n</document>' for m in trouves)
    r = client.messages.create(
        model=MODELE,
        max_tokens=1500,
        system=SYSTEME + """
Réponds uniquement à partir des documents fournis.
Cite la source de chaque information entre crochets, par exemple [disque-plein.md § Résolution].
Si les documents ne contiennent pas la réponse, réponds exactement : « Je ne sais pas d'après les runbooks. »""",
        messages=[{"role": "user", "content": f"<documents>\n{docs}\n</documents>\n\nQuestion : {question}"}],
    )
    return texte(r)

## for f in sorted(pathlib.Path("runbooks").glob("*.md")):
##     t = f.read_text()
##     print(f"{f.name:32} {len(t):6} caractères  {compter(t):5} tokens")
## 
## logs = pathlib.Path("logs.txt").read_text()
## print(f"logs.txt : {compter(logs)} tokens")

## print(demander("Le disque du nœud est plein, je supprime /var/lib/etcd ?"))

## for a in ALERTES:   # les 8 alertes de l'annexe C
##     print(classer(a).model_dump_json())


## for q in ["Quel service pose problème, et depuis quelle heure ?",
##           "Combien de redémarrages de l'api-gateway, et pourquoi ?",
##           "Le problème du paiement vient-il de chez nous ou du fournisseur ?"]:
##     print(analyser(q), "\n")

##print(repondre("Peut-on supprimer /var/lib/etcd pour libérer de la place ? "))

reussis = 0
for question, attendu in QUESTIONS:
    rep = repondre(question)
    print(rep)
    ok = (attendu in rep) if attendu else ("je ne sais pas" in rep.lower())
    reussis += ok
    print(("✅" if ok else "❌"), question)
print(f"Score : {reussis}/{len(QUESTIONS)}")