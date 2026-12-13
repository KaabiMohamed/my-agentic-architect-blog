from schemas import Diagram

d = Diagram("Listen to yourself en un coup d'œil", 1360, 640, name="Fiche listen to yourself")

d.box("svc", 40, 300, 180, 72, "Service", kind="service", sub="valide la commande")
d.box("db", 1000, 186, 190, 100, "Base du service", kind="donnees", shape="cylinder", sub="état local")

# Le chemin naïf : écrire en base, puis publier.
d.edge("naif", "svc", "db", exit=(0.5, 0), entry=(0.5, 0), points=[(130, 110), (1095, 110)],
       dashed=True, color="#dc2626")
d.text("naif-l", 150, 74, 600, 24, "Sans le pattern : écrire en base, puis publier", size=13, color="#dc2626")
d.box("panne", 560, 82, 380, 56, "✕ dual write : arrêt entre les deux", kind="risque", size=14,
      sub="la base et les autres services divergent")

# Une seule écriture : le journal du broker.
d.frame("log", 300, 230, 260, 210, "Seule écriture", kind="systeme")
d.box("brk", 330, 300, 200, 72, "Broker", kind="externe", sub="journal durable")
d.edge("e1", "svc", "brk", "1 · publie", offset=(0, -14))

d.box("self", 660, 200, 220, 72, "Consommateur interne", kind="agent", size=14, sub="le même service")
d.box("autres", 660, 400, 220, 72, "Autres services", kind="service", sub="facturation, stock")
d.edge("e2", "brk", "self", exit=(1, 0.3), entry=(0, 0.5))
d.text("e2-l", 590, 260, 120, 22, "2 · se relit", size=13)
d.edge("e3", "self", "db", "3 · met à jour", offset=(0, -14))
d.edge("e4", "brk", "autres", exit=(1, 0.7), entry=(0, 0.5))
d.text("e4-l", 520, 452, 140, 22, "4 · consomment", size=13)

d.box("prix", 930, 390, 400, 60, "Prix : le service ne relit pas tout de suite", kind="note", size=14,
      sub="sa propre écriture (pas de read-your-writes)")

d.text("note", 30, 580, 1300, 40,
       "La base du service et les autres consommateurs dérivent du même événement : ils ne peuvent pas diverger, ils peuvent seulement être en retard.",
       size=14, italic=True, color="#475569")
