from schemas import Diagram

TYPE_SCHEMA = "etats"

ROUGE = "#dc2626"

d = Diagram("La booking saga en workflow : états, pivot et compensations", 1330, 640, name="Booking workflow")

d.box("debut", 20, 148, 110, 50, "Intention\napprouvable", kind="externe", shape="ellipse", size=13)
d.box("pricing", 170, 138, 160, 70, "PRICING", kind="service", size=15, sub="repricing · activity")
d.box("approval", 420, 138, 210, 70, "AWAITING_APPROVAL", kind="humain", size=15, sub="signal du voyageur\ntimer = validité de l'offre")

d.frame("saga", 720, 85, 590, 160, "BOOKING : saga", kind="systeme")
d.box("pnr", 740, 138, 160, 70, "Création du PNR", kind="agent", size=14, sub="compensation :\nannulation du PNR")
d.box("auth", 920, 138, 160, 70, "Autorisation\ndu paiement", kind="agent", size=14, sub="compensation :\nlibération")
d.box("ticket", 1100, 138, 170, 70, "Émission du billet", kind="note", size=14, sub="pivot : plus de\ncompensation au-delà")

d.box("prix", 170, 330, 160, 56, "Prix changé", kind="externe", shape="ellipse", size=14)
d.box("expire", 420, 330, 210, 56, "Expirée ou refusée", kind="externe", shape="ellipse", size=14)
d.box("comp", 740, 320, 340, 76, "Compensations", kind="risque", size=15,
      sub="ordre inverse, par clé d'intention ; exécutées\nmême si le workflow est annulé")
d.box("ticketed", 1100, 320, 170, 76, "TICKETED", kind="outil", size=15, sub="capture du paiement\nretriable jusqu'au succès")
d.box("failed", 835, 470, 150, 50, "FAILED", kind="risque", shape="ellipse", size=14)
d.box("ok", 1110, 470, 150, 50, "Confirmé", kind="outil", shape="ellipse", size=14)

d.edge("e0", "debut", "pricing", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e1", "pricing", "approval", "prix\ninchangé", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -26))
d.edge("e2", "approval", "pnr", "accord sur\nl'empreinte", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -26))
d.edge("e3", "pnr", "auth", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e4", "auth", "ticket", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e5", "pricing", "prix", "résultat normal,\npas une erreur", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e6", "approval", "expire", "timer échu, refus,\nou autre empreinte", exit=(0.5, 1), entry=(0.5, 0))
d.edge("f1", "pnr", "comp", "échec", exit=(0.3, 1), entry=(0.15, 0), color=ROUGE, dashed=True)
d.edge("f2", "auth", "comp", "échec", exit=(0.5, 1), entry=(0.76, 0), color=ROUGE, dashed=True)
d.edge("f3", "ticket", "comp", "échec avant\némission", exit=(0.15, 1), entry=(1, 0.3),
       color=ROUGE, dashed=True, offset=(-8, -4))
d.edge("e7", "ticket", "ticketed", "billet émis", exit=(0.6, 1), entry=(0.6, 0), offset=(42, 0))
d.edge("e8", "comp", "failed", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e9", "ticketed", "ok", exit=(0.5, 1), entry=(0.5, 0))

d.text("cle", 20, 560, 1290, 70,
       "La clé d'intention est le workflowId : elle identifie chaque écriture et chaque compensation, à chaque tentative et à chaque rejeu.\n"
       "Une compensation est enregistrée avant son étape : si l'appel expire, l'effet existe peut-être, et elle doit tolérer « introuvable ».\n"
       "Après le pivot, on ne compense plus : on réessaie, puis on escalade.",
       size=14, italic=True, color="#475569")
