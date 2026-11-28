from schemas import Diagram

d = Diagram("Assistant de voyage IA · C4 niveau 1 : system context", 1080, 590, name="C4 context")

d.box("voyageur", 40, 255, 150, 70, "Voyageur", kind="humain", sub="personne")
d.box("assistant", 270, 250, 170, 80, "Assistant IA externe", kind="externe", size=15,
      sub="assistant généraliste\nou agent maison")
d.box("plateforme", 560, 225, 220, 130, "Plateforme de voyage\nagent-ready", kind="agent", size=17,
      sub="le système qu'on conçoit")
d.box("fournisseurs", 890, 105, 170, 76, "Suppliers", kind="externe", size=15, sub="compagnies, hôtels\nvia GDS / NDC")
d.box("paiement", 890, 252, 170, 76, "Payment", kind="externe", size=15, sub="PSP")
d.box("idp", 890, 400, 170, 76, "Identity provider", kind="externe", size=15, sub="OAuth2 / OIDC")
d.box("conseiller", 580, 470, 180, 70, "Agent humain", kind="humain", sub="reprend les edge cases")

d.edge("e1", "voyageur", "assistant", "demande", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "assistant", "plateforme", "MCP · A2A · REST", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e3", "plateforme", "fournisseurs", "booking", exit=(1, 0.2), entry=(0, 0.5), points=[(805, 251), (805, 143)], at=0.75, offset=(0, -13))
d.edge("e4", "plateforme", "paiement", "paie", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e5", "plateforme", "idp", "tokens", exit=(1, 0.8), entry=(0, 0.5), points=[(805, 329), (805, 438)], at=0.75, offset=(0, -13))
d.edge("e6", "plateforme", "conseiller", "escalade", exit=(0.5, 1), entry=(0.5, 0), start_arrow="block", offset=(40, 0))
d.edge("e7", "assistant", "idp", "consentement du voyageur", exit=(0.5, 1), entry=(0, 0.75), points=[(355, 457)], dashed=True, at=-0.1)

d.text("note", 40, 555, 1000, 30,
       "L'assistant converse et propose ; la plateforme décide, exécute et enregistre.",
       size=14, italic=True, color="#475569")
