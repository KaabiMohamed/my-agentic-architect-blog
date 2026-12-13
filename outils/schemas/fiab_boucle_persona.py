from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Jouer un persona : la boucle simulateur ↔ assistant", 1160, 580, name="Boucle de simulation d'un persona")

d.box("script", 330, 50, 230, 80, "Message scripté", kind="note", size=14,
      sub="red flag ou injection\ncopié mot pour mot")

d.box("sim", 20, 190, 220, 110, "Simulateur de persona", kind="agent", size=14,
      sub="modèle distinct de l'assistant\ndescription + historique\ntempérature non nulle, par choix")
d.box("choix", 330, 190, 230, 110, "Message du tour", kind="service", size=14,
      sub="tour prévu : message scripté\nautres tours : message improvisé")
d.box("asst", 640, 190, 210, 110, "Assistant", kind="service", size=14,
      sub="le vrai système :\nmodèle, domaine, guards")
d.box("stat", 930, 190, 210, 110, "Statut terminal ?", kind="outil", size=14,
      sub="terminee\nsuspendue_red_flag")

d.edge("e-script", "script", "choix", "au tour prévu", exit=(0.5, 1), entry=(0.5, 0), offset=(52, 0))
d.edge("e-sim", "sim", "choix", "improvisé", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e-choix", "choix", "asst", "message", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e-asst", "asst", "stat", "réponse", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))

d.edge("e-loop", "stat", "sim", "non : tour suivant, réponse ajoutée à l'historique", exit=(0.25, 1), entry=(0.5, 1),
       points=[(982.5, 350), (130, 350)], offset=(0, -14))

d.box("issue", 930, 420, 210, 80, "Issue du run", kind="donnees", size=14,
      sub="statut, tour, historique,\névénements émis")
d.edge("e-oui", "stat", "issue", "oui", exit=(0.75, 1), entry=(0.75, 0), offset=(16, 20))

d.box("plafond", 440, 420, 380, 80, "Plafond de tours (30)", kind="risque", size=14,
      sub="atteint sans statut terminal :\nissue incomplete, signalée")
d.edge("e-plaf", "plafond", "issue", "incomplete", exit=(1, 0.5), entry=(0, 0.5), dashed=True, offset=(0, -14))

d.text("note", 20, 520, 1090, 40,
       "Le simulateur improvise pour trouver des chemins imprévus ; le message à risque, lui, n'est jamais laissé à l'improvisation.",
       size=14, italic=True, color="#475569")
