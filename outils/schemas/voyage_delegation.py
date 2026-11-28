from schemas import Diagram

d = Diagram("Agir au nom du voyageur : un jeton plus étroit à chaque saut", 1210, 590, name="Délégation d'identité")

d.box("idp", 245, 85, 180, 64, "Fournisseur d'identité", kind="externe", size=14, sub="OAuth2 / OIDC")

d.box("voyageur", 40, 225, 150, 70, "Voyageur", kind="humain")
d.box("assistant", 260, 225, 150, 70, "Assistant IA", kind="agent")
d.box("sts", 510, 225, 160, 70, "Service de jetons", kind="service", size=15, sub="STS, token exchange")
d.frame("plateforme", 740, 185, 440, 135, "Plateforme de voyage", kind="systeme")
d.box("outil", 770, 225, 160, 70, "Outil « réserver »", kind="outil", size=15)
d.box("systeme", 1015, 220, 150, 80, "Réservations", kind="donnees", shape="cylinder", size=15, sub="système de référence")

d.edge("e1", "voyageur", "idp", "1 · se connecte, consent", exit=(0.5, 0), entry=(0, 0.5), points=[(115, 117)], at=0.2)
d.edge("e2", "idp", "assistant", "2 · jeton délégué", exit=(0.5, 1), entry=(0.5, 0), offset=(64, 0))
d.edge("e3", "assistant", "sts", "3 · échange", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e4", "sts", "outil", "4 · jeton court", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e5", "outil", "systeme", "5 · réserve", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))

d.box("j1", 220, 345, 230, 78, "Jeton du voyageur", kind="note", size=14,
      sub="audience : assistant\nscopes : voyage.lire, voyage.réserver")
d.box("j2", 590, 345, 250, 78, "Jeton court et restreint", kind="note", size=14,
      sub="audience : outil « réserver »\nscope : voyage.réserver · quelques minutes")
d.edge("t1", "j1", "assistant", None, exit=(0.5, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#ca8a04")
d.edge("t2", "j2", "outil", None, exit=(0.5, 0), entry=(0.3, 1), points=[(715, 320), (818, 320)], dashed=True, arrow="none", color="#ca8a04")

d.edge("ciba", "outil", "voyageur", "confirmation explicite, hors du modèle (CIBA)", exit=(0.6, 1), entry=(0.5, 1),
       points=[(866, 470), (115, 470)], dashed=True, color="#db2777", at=0.1)

d.text("note", 40, 530, 1120, 40,
       "Aucun agent ne reçoit le jeton complet du voyageur. Les garde-fous sont dans le code : scopes, audience, confirmation.",
       size=14, italic=True, color="#475569")
