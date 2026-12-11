from schemas import Diagram

d = Diagram("ACP et UCP : deux adaptateurs fins, un même cœur de checkout", 1160, 600, name="ACP et UCP")

d.box("agent_acp", 30, 140, 190, 70, "Agent ACP", kind="agent", sub="REST ou MCP")
d.box("agent_ucp", 30, 340, 190, 70, "Agent UCP", kind="agent", sub="REST, MCP ou A2A")

d.frame("plateforme", 250, 80, 880, 420, "Plateforme e-commerce : merchant of record", kind="systeme")

d.box("ad_acp", 280, 125, 230, 100, "Adaptateur ACP", kind="outil",
      sub="statuts et messages ACP\ntoken délégué\nwebhooks signés", size=15)
d.box("ad_ucp", 280, 325, 230, 100, "Adaptateur UCP", kind="outil",
      sub="statuts UCP, continue_url\nhandlers et mandats\nsignatures HTTP", size=15)

d.box("coeur", 590, 125, 220, 300, "Cœur de checkout", kind="service",
      sub="session et cartVersion\ntotaux autoritatifs\nidempotency store\nrègles d'approval\nport Paiement", size=16)

d.box("orch", 880, 125, 210, 80, "Orchestrator", kind="service", sub="checkout saga")
d.box("wms", 880, 245, 210, 46, "WMS : stock", kind="donnees", size=14)
d.box("psp", 880, 310, 210, 46, "PSP du marchand", kind="externe", size=14)
d.box("oms", 880, 375, 210, 46, "OMS : commandes", kind="donnees", size=14)

d.edge("e1", "agent_acp", "ad_acp", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "agent_ucp", "ad_ucp", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e3", "ad_acp", "coeur", exit=(1, 0.5), entry=(0, 0.1667))
d.edge("e4", "ad_ucp", "coeur", exit=(1, 0.5), entry=(0, 0.8333))
d.edge("e5", "coeur", "orch", "saga", exit=(1, 0.133), entry=(0, 0.5), offset=(0, -12))
d.edge("s1", "orch", "wms", exit=(1, 0.5), entry=(1, 0.5), points=[(1110, 165), (1110, 268)])
d.edge("s2", "orch", "psp", exit=(1, 0.5), entry=(1, 0.5), points=[(1110, 165), (1110, 333)])
d.edge("s3", "orch", "oms", exit=(1, 0.5), entry=(1, 0.5), points=[(1110, 165), (1110, 398)])

d.text("note", 30, 520, 1100, 60,
       "Les adaptateurs traduisent les formats, les statuts et les signatures ; ils ne portent aucune règle métier.\n"
       "Le cœur décide une seule fois : prix, stock, idempotence, approval. Les événements de commande partent de l'outbox vers chaque adaptateur.",
       size=14, italic=True, color="#475569")
