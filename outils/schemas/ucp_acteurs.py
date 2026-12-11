from schemas import Diagram

d = Diagram("UCP : découverte, négociation, paiement", 1180, 790, name="UCP acteurs")

d.frame("decouverte", 20, 190, 1140, 270, "Découverte et négociation", kind="zone")
d.frame("paiement", 20, 480, 1140, 230, "Paiement", kind="systeme")

acteurs = [
    ("cp", 140, 180, "Credential provider", "externe", "wallet, tokenisation"),
    ("pf", 430, 200, "Platform", "agent", "agent, app, super app"),
    ("bz", 800, 200, "Business", "service", "merchant of record"),
    ("psp", 1060, 180, "PSP", "externe", "autorise, débite"),
]
X = {}
for id, cx, w, label, kind, sub in acteurs:
    X[id] = cx
    d.box(id, cx - w / 2, 105, w, 64, label, kind=kind, sub=sub, size=15)
    d.edge(f"vie-{id}", None, None, p0=(cx, 169), p1=(cx, 725), arrow="none", dashed=True, color="#94a3b8", width=1.2)

messages = [
    (230, "pf", "bz", "1 · lit /.well-known/ucp (mis en cache)", False),
    (270, "bz", "pf", "2 · services, capabilities, payment handlers, keys", True),
    (310, "pf", "bz", "3 · create checkout + UCP-Agent (URL du profil)", False),
    (350, "bz", "pf", "4 · récupère le profil platform", False),
    (430, "bz", "pf", "6 · checkout + capabilities actives", True),
    (530, "pf", "cp", "7 · exécute le handler", False),
    (570, "cp", "pf", "8 · token opaque", True),
    (610, "pf", "bz", "9 · complete checkout (token ou mandat)", False),
    (650, "bz", "psp", "10 · débite", False),
    (690, "bz", "pf", "11 · completed + order", True),
]
for i, (y, s, t, label, retour) in enumerate(messages):
    d.edge(f"m{i + 1}", None, None, label, p0=(X[s], y), p1=(X[t], y), dashed=retour, offset=(0, -13), size=13)

d.box("inter", X["bz"] - 150, 372, 300, 34, "5 · intersection : nom, version, extensions", kind="note", size=13)

d.text("note", 20, 742, 1140, 30,
       "Le business choisit les capabilities actives (server-selects). Le token va du credential provider au PSP sans que la platform voie la carte.",
       size=14, italic=True, color="#475569")
