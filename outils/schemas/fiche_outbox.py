from schemas import Diagram

d = Diagram("Transactional outbox en un coup d'œil", 1360, 640, name="Fiche outbox")

d.box("svc", 40, 250, 190, 76, "Service", kind="service", sub="logique métier")
d.box("brk", 960, 400, 150, 72, "Broker", kind="externe", sub="Kafka, file, bus")

# Le chemin naïf, en rouge : ce que le pattern neutralise.
d.edge("naif", "svc", "brk", exit=(0.5, 0), entry=(0.5, 0), points=[(135, 110), (1035, 110)],
       dashed=True, color="#dc2626")
d.text("naif-l", 160, 74, 600, 24, "Sans outbox : publier en direct après le commit", size=13, color="#dc2626")
d.box("panne", 560, 82, 360, 56, "✕ arrêt entre commit et publication", kind="risque", size=14,
      sub="l'état a changé, l'événement est perdu")

# La transaction unique.
d.frame("tx", 330, 190, 330, 320, "Une seule transaction", kind="systeme")
d.box("etat", 360, 236, 270, 72, "Table métier", kind="donnees", sub="nouvel état")
d.box("outbox", 360, 400, 270, 72, "Table outbox", kind="donnees", sub="événement à publier")
d.edge("e1", "svc", "etat", exit=(1, 0.3), entry=(0, 0.5), points=[(300, 273), (300, 272)])
d.text("e1-l", 236, 236, 100, 20, "1 · état", size=13)
d.edge("e2", "svc", "outbox", exit=(1, 0.8), entry=(0, 0.5), points=[(290, 311), (290, 436)])
d.text("e2-l", 236, 400, 100, 20, "2 · événement", size=13)

# Après le commit.
d.box("relais", 730, 400, 160, 72, "Relais", kind="outil", sub="polling ou CDC")
d.box("conso", 1190, 400, 150, 72, "Consommateur", kind="agent", sub="idempotent")
d.edge("e3", "outbox", "relais", "3 · lit", offset=(0, -14))
d.edge("e4", "relais", "brk", "4 · publie", offset=(0, -14))
d.edge("e5", "brk", "conso", "5 · traite", offset=(0, -14))
d.box("dbl", 930, 500, 410, 56, "Doublon possible : livraison at-least-once", kind="note", size=14,
      sub="le consommateur dédoublonne par event_id")

d.text("note", 30, 584, 1260, 40,
       "L'état et l'événement sont écrits ensemble, ou pas du tout. Le relais republie jusqu'au succès : aucune perte, des doublons possibles.",
       size=14, italic=True, color="#475569")
