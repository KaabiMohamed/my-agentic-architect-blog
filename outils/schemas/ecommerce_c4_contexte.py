from schemas import Diagram

d = Diagram("Assistant e-commerce IA · C4 niveau 1 : system context", 1080, 590, name="C4 context e-commerce")

d.box("client", 40, 255, 150, 70, "Client", kind="humain", sub="personne")
d.box("assistant", 270, 250, 170, 80, "Assistant IA externe", kind="externe", size=15,
      sub="assistant généraliste\nou agent maison")
d.box("plateforme", 560, 225, 220, 130, "Plateforme e-commerce\nagent-ready", kind="agent", size=17,
      sub="le système qu'on conçoit")
d.box("vendeurs", 890, 105, 170, 76, "Vendeurs", kind="externe", size=15, sub="marques, marketplace\ncatalogue et stock")
d.box("psp", 890, 252, 170, 76, "Payment", kind="externe", size=15, sub="PSP")
d.box("transport", 890, 400, 170, 76, "Carriers", kind="externe", size=15, sub="livraison, suivi\nretours")
d.box("idp", 270, 470, 170, 70, "Identity provider", kind="externe", size=14, sub="OAuth2 / OIDC")
d.box("support", 580, 470, 180, 70, "Service client", kind="humain", sub="reprend les edge cases")

d.edge("e1", "client", "assistant", "demande", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "assistant", "plateforme", "MCP · A2A · REST", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e3", "plateforme", "vendeurs", "catalogue", exit=(1, 0.2), entry=(0, 0.5), points=[(805, 251), (805, 143)], at=0.0, offset=(-42, 0))
d.edge("e4", "plateforme", "psp", "paie", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e5", "plateforme", "transport", "expédie", exit=(1, 0.8), entry=(0, 0.5), points=[(805, 329), (805, 438)], at=0.75, offset=(0, -13))
d.edge("e6", "plateforme", "support", "escalade", exit=(0.5, 1), entry=(0.5, 0), start_arrow="block", offset=(40, 0))
d.edge("e7", "assistant", "idp", "consentement", exit=(0.5, 1), entry=(0.5, 0), dashed=True, offset=(52, 0))

d.text("note", 40, 555, 1000, 30,
       "L'assistant converse et propose ; la plateforme décide, exécute et enregistre.",
       size=14, italic=True, color="#475569")
