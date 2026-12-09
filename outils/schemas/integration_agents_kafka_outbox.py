from schemas import Diagram

d = Diagram("Consommer, décider, publier : at-least-once sans doublon d'effet", 1120, 720, name="Agent, outbox et offsets")

acteurs = [
    ("k", 120, "Kafka", "donnees", "booking.disrupted.v1"),
    ("w", 350, "Agent worker", "agent", "consumer"),
    ("p", 580, "Postgres", "donnees", "dedup · décisions · outbox"),
    ("l", 810, "Model gateway, MCP", "outil", "LLM · lectures"),
    ("r", 1010, "Relais CDC", "service", "→ rebooking.proposed.v1"),
]
X = {}
for id, cx, label, kind, sub in acteurs:
    X[id] = cx
    w = 190 if id != "r" else 170
    d.box(id, cx - w / 2, 80, w, 60, label, kind=kind, sub=sub, size=14)
    d.edge(f"vie-{id}", None, None, p0=(cx, 140), p1=(cx, 600), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "k", "w", 180, "1 · poll : pnr=ABC123, eventId=E1")
msg("m2", "w", "p", 225, "2 · E1 déjà traité ?")
msg("m3", "p", "w", 260, "non", dashed=True)
msg("m4", "w", "l", 305, "3 · lire le PNR, proposer (structured output)")
msg("m5", "l", "w", 340, "options A, B", dashed=True)

d.frame("tx", 300, 358, 300, 84, "Une transaction", kind="systeme")
msg("m6", "w", "p", 425, "4 · décision + outbox + processed(E1)", color="#4f46e5", width=2.4)

msg("m7", "w", "k", 480, "5 · commit offset")
msg("m8", "p", "r", 530, "6 · lit l'outbox (journal de réplication)")
msg("m9", "r", "k", 575, "7 · publie, key = pnr", points=[(1010, 575)], dashed=False)

# Points de panne
d.text("c1", 615, 362, 185, 40, "Panne avant 4 : rejeu,\nle LLM est rappelé", size=13, bold=True, color="#dc2626")
d.text("c2", 615, 440, 185, 40, "Panne entre 4 et 5 : rejeu,\nE1 déjà traité, on saute", size=13, bold=True, color="#dc2626")

d.text("note", 40, 625, 1040, 70,
       "Le relais publie au moins une fois : l'identifiant de l'événement sortant est déterministe (E1:proposal),\n"
       "les consommateurs dédoublonnent dessus. Le LLM n'est jamais rappelé pour un événement déjà décidé :\n"
       "la décision enregistrée fait foi, même si un nouvel appel aurait produit un autre texte.",
       size=14, italic=True, color="#475569")
