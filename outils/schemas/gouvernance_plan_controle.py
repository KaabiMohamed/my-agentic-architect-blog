from schemas import Diagram

d = Diagram("Le control plane de gouvernance autour des agents et des outils", 1180, 660, name="Gouvernance")

# Control plane
d.frame("cp", 40, 80, 1100, 150, "Control plane de gouvernance", kind="systeme")
d.box("registry", 70, 120, 210, 80, "Agent & tool registry", kind="service", size=14,
      sub="owner · scopes · evals · statut")
d.box("policy", 350, 120, 240, 80, "Policy engine (PDP)", kind="service", size=14, sub="policy-as-code · OPA")
d.box("budget", 630, 120, 240, 80, "Quotas et budgets", kind="donnees", size=14, sub="par tenant · par agent")
d.box("kill", 890, 120, 220, 80, "Kill switch", kind="risque", size=14, sub="agent · outil · tenant")

d.edge("r-p", "registry", "policy", "bundle", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -13))

# Runtime
d.frame("rt", 40, 270, 1100, 300, "Runtime", kind="zone")
d.box("a1", 70, 315, 200, 50, "Assistant voyage", kind="agent", size=14)
d.box("a2", 70, 385, 200, 50, "Agent servicing", kind="agent", size=14)
d.box("gw", 330, 330, 780, 90, "Tool gateway (PEP)", kind="outil", size=15,
      sub="identité · tenant · décision de policy · budget · approval · écriture d'audit")

d.edge("p-gw", "policy", "gw", "allow / deny\n+ obligations", exit=(0.5, 1), entry=(140 / 780, 0), start_arrow="block", offset=(0, 2))
d.edge("b-gw", "budget", "gw", "quota restant", exit=(0.5, 1), entry=(420 / 780, 0), start_arrow="block")
d.edge("k-gw", "kill", "gw", "stop", exit=(0.5, 1), entry=(670 / 780, 0), dashed=True, color="#dc2626")

d.edge("a1-gw", "a1", "gw", "tool call", exit=(1, 0.5), entry=(0, 10 / 90), offset=(0, -12))
d.edge("a2-gw", "a2", "gw", exit=(1, 0.5), entry=(0, 80 / 90))

# Outils
tools = [("t1", 380, "search_offers", "lecture"), ("t2", 560, "create_booking", "écriture · approval"),
         ("t3", 740, "refund_booking", "écriture · plafond")]
for id, x, label, sub in tools:
    d.box(id, x, 480, 160, 60, label, kind="outil", size=14, sub=sub)
    d.edge(f"gw-{id}", "gw", id, exit=((x + 80 - 330) / 780, 1), entry=(0.5, 0))

d.box("audit", 930, 470, 180, 80, "Audit log", kind="donnees", shape="cylinder", size=14, sub="append-only · WORM")
d.edge("gw-audit", "gw", "audit", "événement", exit=(690 / 780, 1), entry=(0.5, 0), offset=(-40, 0))

d.box("approval", 70, 470, 200, 70, "Approval service", kind="humain", size=14, sub="CIBA · push")
d.edge("gw-ap", "gw", "approval", exit=(20 / 780, 1), entry=(1, 0.5), points=[(350, 505)])

d.text("note", 40, 600, 1100, 40,
       "Les agents n'appellent jamais un outil en direct : chaque tool call passe par le PEP, qui décide, compte et trace.",
       size=14, italic=True, color="#475569")
