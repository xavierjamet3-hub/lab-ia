import datetime
import random

random.seed(42)
services = ["api-gateway", "paiement", "catalogue", "auth"]
debut = datetime.datetime(2026, 11, 21, 2, 0, 0)
lignes = []
for i in range(600):
    t = debut + datetime.timedelta(seconds=i * 6)
    s = random.choice(services)
    niveau, msg = "INFO", f"GET /health 200 {random.randint(2, 9)}ms"
    if s == "paiement" and i > 350:
        niveau, msg = random.choice([
            ("WARN", f"appel fournisseur lent {random.randint(1800, 3500)}ms"),
            ("ERROR", "timeout fournisseur après 5000ms"),
            ("INFO", f"POST /payer 200 {random.randint(1500, 2600)}ms"),
        ])
    elif s == "api-gateway" and i % 97 == 0:
        niveau, msg = "WARN", "redémarrage du pod api-gateway-7f9c (OOMKilled)"
    lignes.append(f"{t.isoformat()} {niveau:5} {s:12} {msg}")

with open("logs.txt", "w") as f:
    f.write("\n".join(lignes))
print(len(lignes), "lignes écrites dans logs.txt")
