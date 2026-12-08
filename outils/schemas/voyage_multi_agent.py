from schemas import Diagram

d = Diagram("Assistant de voyage : un router, trois agents qui proposent, un workflow qui écrit", 1180, 720,
            name="Voyage multi-agent")

d.box("voyageur", 40, 100, 150, 66, "Voyageur", kind="humain")
d.box("router", 250, 92, 200, 82, "Router", kind="agent", size=15, sub="classifier, structured output\nle code choisit la route")
d.edge("e-v", "voyageur", "router", "message", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -12))

d.box("conseiller", 250, 250, 200, 62, "Conseiller", kind="humain", sub="hors périmètre ou doute")
d.edge("e-c", "router", "conseiller", "escalade", exit=(0.5, 1), entry=(0.5, 0), offset=(36, 0))

d.frame("agents", 520, 70, 620, 345, "Agents spécialisés : lecture et proposition", kind="systeme")
agents = [
    ("search", 110, "Search agent", "options et prix", "search_offers · reprice_offer", "lecture seule"),
    ("servicing", 215, "Servicing agent", "change, cancel, refund", "get_booking · quote_change · quote_refund", "lecture seule, sur le dossier"),
    ("disruption", 320, "Disruption agent", "orchestrator-workers", "get_flight_status · workers en parallèle", "alternatives : compagnie, partenaires, train"),
]
for id, y, label, sub, tools, tsub in agents:
    d.box(id, 545, y, 190, 70, label, kind="agent", size=14, sub=sub)
    d.box("t-" + id, 775, y + 5, 340, 60, tools, kind="outil", size=13, sub=tsub)
    d.edge("et-" + id, id, "t-" + id, exit=(1, 0.5), entry=(0, 0.5))
    d.edge("er-" + id, "router", id, exit=(1, 0.5), entry=(0, 0.5), points=[(490, 133), (490, y + 35)])
d.text("t-int", 458, 100, 60, 20, "intention", size=12, color="#475569")

d.box("event", 250, 420, 200, 56, "Vol annulé", kind="externe", size=14, sub="événement Kafka")
d.edge("e-ev", "event", "disruption", exit=(1, 0.5), entry=(0.2, 1), points=[(583, 448)])

d.frame("wf", 520, 480, 620, 150, "", kind="zone")
d.text("wf-lab", 700, 488, 425, 20, "WORKFLOW D'ÉCRITURE : CODE, PAS DE MODÈLE", size=13, bold=True, color="#475569", align="right")
etapes = [
    ("valid", "Valider", "schéma, droits,\npolitique", "service"),
    ("reprice", "Repricing", "l'offre expire", "service"),
    ("confirm", "Confirmation", "voyageur,\nhors modèle", "humain"),
    ("saga", "Booking saga", "idempotency key,\ncompensation", "service"),
]
for i, (id, label, sub, kind) in enumerate(etapes):
    x = 575 + i * 142
    d.box(id, x, 525, 125, 80, label, kind=kind, size=14, sub=sub)
    if i:
        d.edge(f"w{i}", etapes[i - 1][0], id, exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-prop", "disruption", "valid", "proposition typée", exit=(0.5, 1), entry=(0.5, 0), at=-0.1, offset=(62, 0), size=12)

d.text("note", 40, 650, 1100, 50,
       "Les trois agents produisent une proposition typée (offre, changement, réacheminement) ; aucun n'a d'outil d'écriture.\n"
       "Seul le workflow écrit dans le system of record, après repricing et confirmation explicite du voyageur.",
       size=14, italic=True, color="#475569")
