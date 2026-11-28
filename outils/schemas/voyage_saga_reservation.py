from schemas import Diagram

d = Diagram("Booking d'un voyage : read-only d'abord, saga ensuite", 1080, 660, name="Booking saga")

ROUGE = "#dc2626"

d.frame("lecture", 40, 80, 1000, 150, "Préparation : read-only", kind="zone")
d.box("rechercher", 60, 135, 200, 64, "Search", kind="service")
d.box("tarifer", 310, 135, 200, 64, "Pricing", kind="service")
d.box("revalider", 560, 135, 200, 64, "Repricing", kind="service", sub="l'offer expire")
d.box("confirmation", 810, 135, 200, 64, "Traveler consent", kind="humain", sub="explicite, out-of-band")
d.edge("l1", "rechercher", "tarifer", exit=(1, 0.5), entry=(0, 0.5))
d.edge("l2", "tarifer", "revalider", exit=(1, 0.5), entry=(0, 0.5))
d.edge("l3", "revalider", "confirmation", exit=(1, 0.5), entry=(0, 0.5))
d.edge("boucle", "revalider", "tarifer", "prix changé ou offer expirée", exit=(0.5, 0), entry=(0.5, 0),
       points=[(660, 113), (410, 113)], dashed=True)

d.frame("saga", 40, 280, 1000, 320, "Saga : write operations, orchestrées", kind="systeme")
d.box("reserver", 60, 335, 200, 64, "Book", kind="agent", sub="idempotency key")
d.box("payer", 310, 335, 200, 64, "Pay", kind="agent", sub="idempotency key")
d.box("emettre", 560, 335, 200, 64, "Ticketing", kind="agent")
d.box("ok", 810, 335, 200, 64, "Voyage confirmé", kind="outil")
d.edge("go", "confirmation", "reserver", "accord", exit=(0.5, 1), entry=(0.5, 0), points=[(910, 255), (160, 255)], at=0.0)
d.edge("s1", "reserver", "payer", exit=(1, 0.5), entry=(0, 0.5))
d.edge("s2", "payer", "emettre", exit=(1, 0.5), entry=(0, 0.5))
d.edge("s3", "emettre", "ok", exit=(1, 0.5), entry=(0, 0.5))

d.box("annuler", 60, 505, 200, 64, "Cancel booking", kind="risque", size=14)
d.box("rembourser", 310, 505, 200, 64, "Refund", kind="risque")
d.edge("c1", "payer", "annuler", "payment failed", exit=(0.5, 1), entry=(0.5, 0), points=[(410, 452), (160, 452)],
       dashed=True, color=ROUGE, at=0.05)
d.edge("c2", "emettre", "rembourser", "ticketing failed", exit=(0.5, 1), entry=(1, 0.5), points=[(660, 537)],
       dashed=True, color=ROUGE, at=-0.2, offset=(0, 0))
d.edge("c3", "rembourser", "annuler", None, exit=(0, 0.5), entry=(1, 0.5), dashed=True, color=ROUGE)

d.text("note", 40, 620, 1000, 30,
       "Chaque write a son idempotency key et sa compensation : un retry ne réserve jamais deux fois.",
       size=14, italic=True, color="#475569")
