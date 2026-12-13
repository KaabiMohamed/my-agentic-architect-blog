from schemas import Diagram

TYPE_SCHEMA = "etats"

d = Diagram("L'agrégat PreConsultation : états, commandes, événements", 1180, 660, name="États de l'agrégat")

d.text("sous-titre", 32, 62, 1100, 24,
       "Sur chaque flèche : la commande, puis l'événement que l'agrégat enregistre (le dépôt l'écrit dans l'outbox).",
       size=14, color="#475569")

d.box("debut", 40, 280, 150, 50, "demarrer", kind="externe", shape="ellipse", size=14)
d.box("encours", 300, 260, 220, 90, "en_cours", kind="agent", size=17, sub="une étape courante")
d.box("suspendue", 780, 100, 260, 90, "suspendue_red_flag", kind="risque", size=16, sub="aucune progression")
d.box("terminee", 780, 265, 260, 80, "terminee", kind="outil", size=16, sub="immuable")
d.box("expiree", 780, 460, 260, 80, "expiree", kind="service", size=16, sub="pas de reprise")

d.edge("e0", "debut", "encours", "pre_consultation\n.started", exit=(1, 0.5), entry=(0, 0.5), size=12)

d.edge("boucle", "encours", "encours", exit=(0.15, 1), entry=(0.45, 1),
       points=[(333, 410), (399, 410)])
d.text("boucle-note", 40, 425, 400, 60,
       "appliquer_tour : slots acceptés, refus motivés ;\nétape complète → step.completed, étape suivante",
       size=13, color="#475569")

d.edge("rf", "encours", "suspendue", "signaler_red_flag\nred_flag.detected",
       exit=(0.7, 0), entry=(0, 0.2), points=[(454, 118)], at=0.3, offset=(0, 20), size=12)
d.edge("lever", "suspendue", "encours", "lever_red_flag\n(humain du cabinet)",
       exit=(0, 0.8), entry=(0.95, 0), points=[(509, 172)], at=-0.4, offset=(0, 22), size=12)

d.edge("fin", "encours", "terminee", "récapitulatif confirmé\nstep.completed\npre_consultation.completed",
       exit=(1, 0.5), entry=(0, 0.5), size=12, offset=(0, 4))

d.edge("exp", "encours", "expiree", "expirer, 7 jours sans activité\npre_consultation.expired",
       exit=(0.7, 1), entry=(0, 0.5), points=[(454, 500)], at=0.35, offset=(0, -20), size=12)
d.edge("exp2", "suspendue", "expiree", "expirer\n7 jours", exit=(1, 0.5), entry=(1, 0.5),
       points=[(1110, 145), (1110, 500)], size=12)

d.box("refus", 560, 565, 580, 66, "Commande hors de propos : refusée, c'est une erreur", kind="note", size=13,
      sub="appliquer_tour en suspendue_red_flag, terminee ou expiree ; lever_red_flag sans red flag.\nexpirer sur terminee ou expiree : sans effet (idempotent), aucun événement.")

d.text("note", 40, 590, 500, 50,
       "Un slot refusé n'est pas une erreur : c'est un\nrefus motivé, rendu au tour suivant.",
       size=13, italic=True, color="#475569")
