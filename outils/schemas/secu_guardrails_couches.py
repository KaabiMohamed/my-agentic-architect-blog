from schemas import Diagram, MUTED

TYPE_SCHEMA = "processus"

d = Diagram("Guardrails · les couches d'un tour", 1240, 720, name="Couches d'un tour")

d.box("msg", 20, 150, 130, 60, "Message\ndu patient", kind="externe", shape="ellipse", size=13)
d.box("rapide", 200, 135, 220, 90, "Guard rapide", kind="agent", size=15,
      sub="chaque message\nbudget 3 s · temperature 0")
d.box("appro", 200, 320, 220, 90, "Guard approfondi", kind="agent", size=15,
      sub="si ambiguous ; il décide\nbudget 10 s · temperature 0")
d.box("redac", 520, 135, 240, 90, "Extraction, validation,\nrédaction", kind="service", size=15)
d.box("output", 830, 135, 200, 90, "Output guard", kind="agent", size=15,
      sub="relit les seuls\ntextes générés")
d.box("envoi", 1105, 150, 120, 60, "Réponse\nau patient", kind="externe", shape="ellipse", size=13)
d.box("repli", 830, 320, 200, 80, "Réponse de\nrepli fixe", kind="risque", size=14)

d.box("esc", 200, 500, 220, 100, "Escalade, par le code", kind="risque", size=15,
      sub="parcours suspendu\nred_flag.detected (outbox)")
d.box("fixe", 480, 515, 200, 70, "Message fixe\nau patient", kind="risque", shape="ellipse", size=13)
d.box("humain", 830, 500, 390, 100, "Relecture humaine, après coup", kind="humain", size=15,
      sub="échanges escaladés · faux positifs\néchantillon des réponses remplacées")

d.edge("e0", "msg", "rapide", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e1", "rapide", "redac", "none", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "rapide", "appro", "ambiguous", exit=(0.5, 1), entry=(0.5, 0), offset=(44, 0))
d.edge("e3", "appro", "redac", "none", exit=(1, 0.5), entry=(0.25, 1), points=[(580, 365)], at=-0.3, offset=(0, -12))
d.edge("e4", "appro", "esc", "red_flag,\ntimeout, erreur", exit=(0.5, 1), entry=(0.5, 0), offset=(58, 0))
d.edge("e5", "rapide", "esc", "red_flag,\ntimeout,\nerreur", exit=(0, 0.75), entry=(0, 0.5),
       points=[(175, 202.5), (175, 550)], at=0.15, offset=(-30, 0), color="#dc2626")
d.edge("e6", "redac", "output", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e7", "output", "envoi", "conforme", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e8", "output", "repli", "non conforme\nou panne", exit=(0.5, 1), entry=(0.5, 0), offset=(52, 0))
d.edge("e9", "repli", "envoi", exit=(1, 0.5), entry=(0.5, 1), points=[(1165, 360)])
d.edge("e10", "esc", "fixe", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e11", "repli", "humain", "échantillon", exit=(0.5, 1), entry=(100 / 390, 0), dashed=True, offset=(42, 0))
d.edge("e12", "esc", "humain", "notification au cabinet : code de cause et identifiants, jamais le texte du patient",
       exit=(0.5, 1), entry=(0.5, 1), points=[(310, 630), (1025, 630)], dashed=True, color="#db2777")

d.text("note-fixe", 470, 595, 240, 20, "ne passe pas par l'output guard", size=12, color=MUTED, align="center")

d.text("legend", 20, 660, 1200, 44,
       "Échec fermé : une panne ou un timeout d'un guard mène à l'issue la plus prudente. Les guards cochent des faits, le code calcule\n"
       "le verdict et décide de l'escalade. Aucun humain n'est sur le chemin critique de la réponse.",
       size=13, italic=True, color=MUTED)
