from schemas import Diagram

TYPE_SCHEMA = "etats"

d = Diagram("La vie d'un événement dans l'outbox", 1180, 560, name="États d'un événement")

d.text("sous-titre", 32, 62, 1120, 24,
       "Livraison at-least-once : un abonné peut être rappelé, jamais oublié. Chaque abonné est suivi à part.",
       size=14, color="#475569")

d.box("debut", 30, 205, 150, 56, "Commit de la\ntransaction", kind="externe", shape="ellipse", size=13)
d.box("adist", 250, 190, 180, 86, "À distribuer", kind="agent", size=16, sub="lu par un relais,\nverrou par ligne")
d.box("partiel", 620, 190, 230, 86, "Traité par abonné", kind="service", size=16,
      sub="(event_id, abonné) enregistré\npour chaque abonné réussi")
d.box("distrib", 930, 190, 220, 86, "Distribué", kind="outil", size=16, sub="gardé jusqu'à la purge,\npreuve pour le rapprochement")
d.box("dead", 620, 390, 230, 86, "Dead letter", kind="risque", size=16, sub="plus rejoué automatiquement ;\nalerte")

d.edge("e0", "debut", "adist", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e1", "adist", "partiel", "le relais appelle\nles abonnés non traités", exit=(1, 0.5), entry=(0, 0.5), size=12)
d.edge("e2", "partiel", "distrib", "tous ont\nréussi", exit=(1, 0.5), entry=(0, 0.5), size=12)
d.edge("e3", "partiel", "adist", "un abonné échoue : échec compté, rejoué au passage suivant",
       exit=(0.3, 0), entry=(0.5, 0), points=[(689, 140), (340, 140)], size=12, offset=(0, -12))
d.edge("e4", "partiel", "dead", "N-ième échec", exit=(0.5, 1), entry=(0.5, 0), size=12, offset=(52, 0))
d.edge("e5", "dead", "adist", "rejeu manuel,\naprès correction", exit=(0, 0.5), entry=(0.5, 1),
       points=[(340, 433)], dashed=True, size=12, at=-0.3, offset=(0, -20))

d.text("note", 30, 500, 1120, 50,
       "Un abonné réussi n'est pas rappelé ; un abonné en échec n'empêche pas les autres. Le marquage suit l'appel, hors de sa transaction :\n"
       "un arrêt entre les deux rappelle l'abonné, qui doit donc être idempotent.",
       size=14, italic=True, color="#475569")
