from schemas import Diagram

TYPE_SCHEMA = "etats"

d = Diagram("Cycle d'une checkout session UCP, et la reprise par l'humain", 1180, 740, name="UCP checkout")

ROUGE = "#dc2626"
INDIGO = "#4f46e5"

d.box("inc", 80, 150, 220, 64, "incomplete", kind="service", sub="messages à résoudre")
d.box("ready", 480, 150, 240, 64, "ready_for_complete", kind="service", sub="tout est collecté")
d.box("gate", 880, 140, 240, 84, "Complete Checkout", kind="humain", sub="après accord du buyer :\ntrusted UI ou mandat AP2")
d.box("esc", 80, 420, 220, 64, "requires_escalation", kind="risque", sub="continue_url obligatoire")
d.box("prog", 480, 420, 240, 64, "complete_in_progress", kind="service", sub="pas d'update, pas de complete")
d.box("done", 880, 420, 240, 64, "completed", kind="outil", sub="order présent, immuable")
d.box("cancel", 880, 290, 170, 64, "canceled", kind="externe", sub="depuis tout état actif", size=14)
d.box("ui", 360, 570, 380, 64, "Le buyer finit sur l'UI du business", kind="humain", sub="ouverte par continue_url")

d.edge("start", None, "inc", "create checkout", p0=(190, 92), entry=(0.5, 0), at=-0.2, offset=(70, 0))
d.edge("e1", "inc", "ready", "infos complètes (update)", exit=(1, 0.35), entry=(0, 0.35), offset=(0, -14))
d.edge("e2", "ready", "inc", "update, erreur recoverable", exit=(0, 0.75), entry=(1, 0.75), dashed=True, offset=(0, 14))
d.edge("e3", "ready", "gate", None, exit=(1, 0.5), entry=(0, 0.5), color=INDIGO, width=2.4)
d.edge("e4", "gate", "done", "sync", exit=(0.85, 1), entry=(0.85, 0), at=0.55)
d.edge("e5", "gate", "prog", "async", exit=(0.15, 1), entry=(0.8, 0), at=0.1, offset=(22, 0))
d.edge("e6", "prog", "done", "traité", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e7", "prog", "esc", "handoff", exit=(0, 0.5), entry=(1, 0.5), offset=(0, -14))
d.edge("e8", "inc", "esc", "requires_buyer_input", exit=(0.18, 1), entry=(0.18, 0), at=-0.35, color=ROUGE)
d.edge("e9", "esc", "inc", "update recoverable", exit=(0.82, 0), entry=(0.82, 1), at=-0.35, dashed=True)
d.edge("e10", "gate", "esc", "requires_buyer_review", exit=(0, 1), entry=(1, 0), at=0.25, color=ROUGE)
d.edge("e11", "esc", "ui", "continue_url", exit=(0.5, 1), entry=(0, 0.5), points=[(190, 602)], color=ROUGE, at=-0.3)
d.edge("e12", "ui", "done", "commande passée", exit=(1, 0.5), entry=(0.5, 1), points=[(1000, 602)], at=-0.3)

d.text("note", 40, 668, 1100, 50,
       "Sans extension AP2, le buyer finalise toujours dans une trusted UI. requires_escalation impose un handoff par continue_url :\nl'agent ne contourne pas une décision que l'API ne sait pas recueillir.",
       size=14, italic=True, color="#475569")
