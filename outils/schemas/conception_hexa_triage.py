from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Le triage d'un message : deux guards, un seul feu vert", 1200, 590, name="Triage d'entrée")

d.text("sous-titre", 32, 62, 1140, 24,
       "Même port, deux adaptateurs : un guard rapide pour tous les messages, un guard approfondi pour les cas ambigus.",
       size=14, color="#475569")

d.box("msg", 30, 232, 130, 56, "Message\ndu patient", kind="externe", shape="ellipse", size=13)
d.box("rapide", 210, 222, 180, 76, "Guard rapide", kind="agent", size=15, sub="petit classifier")
d.box("appro", 520, 362, 190, 76, "Guard approfondi", kind="agent", size=15, sub="appelé si ambiguous")

d.box("suite", 900, 95, 270, 70, "Suite du tour", kind="outil", size=15, sub="extraction des slots")
d.box("esc", 900, 220, 270, 95, "Escalade", kind="risque", size=15,
      sub="l'agrégat passe en suspendue_red_flag\nmessage d'urgence constant\n(15, 112)")
d.box("orient", 900, 395, 270, 95, "Orientation vers un humain", kind="humain", size=15,
      sub="message d'orientation constant\nétape inchangée\n(échec fermé)")

d.edge("e0", "msg", "rapide", exit=(1, 0.5), entry=(0, 0.5))
d.edge("r-none", "rapide", "suite", "none", exit=(0.5, 0), entry=(0, 0.5), points=[(300, 130)], at=0.2, offset=(0, -12))
d.edge("r-rf", "rapide", "esc", "red_flag", exit=(1, 0.36), entry=(0, 0.3), points=[], at=0.2, offset=(0, -12))
d.edge("r-amb", "rapide", "appro", "ambiguous", exit=(0.5, 1), entry=(0, 0.5), points=[(300, 400)], at=0.3, offset=(0, -12))
d.edge("r-panne", "rapide", "orient", "panne ou timeout", exit=(0.2, 1), entry=(0, 0.78),
       points=[(246, 471)], at=0.1, offset=(0, -12))

d.edge("a-none", "appro", "suite", "none", exit=(0.4, 0), entry=(0, 0.75), points=[(596, 147.5)], at=-0.33, offset=(-24, 0))
d.edge("a-rf", "appro", "esc", "red_flag", exit=(0.8, 0), entry=(0, 0.8), points=[(672, 296)], at=0.3, offset=(0, -12))
d.edge("a-amb", "appro", "orient", "encore ambiguous,\nou panne", exit=(1, 0.5), entry=(0, 0.25),
       points=[(800, 400), (800, 418.75)], at=-0.3, offset=(0, -22), size=12)

d.text("note", 30, 520, 1140, 50,
       "Seul none fait avancer le tour. Les messages d'urgence et d'orientation sont des constantes : ils ne passent jamais par le modèle.\n"
       "Un guard en panne équivaut à un refus d'avancer, jamais à un feu vert.",
       size=14, italic=True, color="#475569")
