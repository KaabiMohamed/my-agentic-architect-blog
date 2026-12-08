from schemas import Diagram

d = Diagram("Plateforme de voyage · C4 niveau 1 : contexte", 1120, 620, name="C4 contexte")

d.box("v", 40, 100, 200, 64, "Voyageur", kind="humain", sub="personne")
d.box("a", 40, 300, 200, 80, "Assistant IA externe", kind="externe", size=14, sub="système externe")
d.box("iam", 40, 480, 200, 70, "Identity provider", kind="externe", size=14, sub="système externe")
d.box("p", 440, 200, 250, 120, "Plateforme de voyage", kind="agent", size=17,
      sub="recherche, tarifie\net réserve des voyages")
d.box("g", 870, 100, 210, 80, "GDS et compagnies", kind="externe", size=14,
      sub="système externe\ninventaire et tarifs")
d.box("pay", 870, 330, 210, 70, "Prestataire de paiement", kind="externe", size=14, sub="système externe")

d.edge("va", "v", "a", "discute avec", exit=(0.5, 1), entry=(0.5, 0), offset=(50, 0))
d.edge("vp", "v", "p", "réserve en direct sur", exit=(1, 0.5), entry=(0, 0.2), offset=(0, -14))
d.edge("ap", "a", "p", "recherche et réserve\nvia MCP", exit=(1, 0.5), entry=(0, 0.75), offset=(18, 24))
d.edge("pg", "p", "g", "interroge les offres\nNDC / EDIFACT", exit=(1, 0.25), entry=(0, 0.5), offset=(0, -24))
d.edge("ppay", "p", "pay", "encaisse via", exit=(1, 0.75), entry=(0, 0.5), offset=(0, 16))
d.edge("aiam", "a", "iam", "obtient un token\ndélégué de", exit=(0.5, 1), entry=(0.5, 0), offset=(62, 0))

d.text("note", 40, 580, 1040, 24,
       "Aucune technologie à ce niveau : le système, ses utilisateurs, ses systèmes externes.",
       size=14, italic=True, color="#475569")
