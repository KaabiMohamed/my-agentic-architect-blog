from schemas import Diagram

d = Diagram("Assistant e-commerce IA · C4 niveau 2 : containers", 1080, 730, name="C4 containers e-commerce")

d.box("assistant", 30, 260, 140, 80, "Assistant IA\nexterne", kind="externe", size=14)
d.frame("plateforme", 230, 80, 810, 600, "Plateforme e-commerce agent-ready", kind="systeme")

d.box("passerelle", 255, 250, 160, 100, "API gateway", kind="service", size=15, sub="authN, scopes,\nrate limiting")
d.box("exposition", 445, 250, 175, 100, "Agent interface", kind="agent", size=15, sub="MCP server, A2A server,\ntool registry")
d.box("orchestrateur", 650, 250, 165, 100, "Orchestrator", kind="agent", size=15, sub="durable workflow,\nsaga, recovery")
d.box("index", 650, 110, 165, 80, "Search index", kind="donnees", shape="cylinder", size=14, sub="catalogue indexé")

services = [("catalogue", "Catalogue"), ("cart", "Cart"), ("payment", "Payment"),
            ("orders", "Orders (OMS)"), ("returns", "Returns")]
for i, (id, label) in enumerate(services):
    y = 110 + i * 80
    d.box(id, 850, y, 165, 60, label, kind="service", size=15)
    d.edge(f"o-{id}", "orchestrateur", id, exit=(1, 0.5), entry=(0, 0.5), points=[(832, 300), (832, y + 30)])

d.box("reference", 850, 520, 165, 80, "Systems of record", kind="donnees", shape="cylinder", size=13,
      sub="PIM, WMS, OMS")
d.box("observabilite", 255, 520, 560, 80, "Observabilité et gouvernance", kind="note", size=15,
      sub="tracing end-to-end · audit · evals · coût des tokens et des tool calls")

d.edge("a-p", "assistant", "passerelle", "MCP · A2A", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("p-e", "passerelle", "exposition", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-o", "exposition", "orchestrateur", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-c", "exposition", "index", "read-first", exit=(0.5, 0), entry=(0, 0.5), points=[(532.5, 150)], at=0.3)
d.edge("s-r", "returns", "reference", "source of truth", exit=(0.5, 1), entry=(0.5, 0), offset=(52, 0))
d.edge("obs", "observabilite", "orchestrateur", None, exit=(0.7, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")
d.edge("obs2", "observabilite", "exposition", None, exit=(0.34, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")
d.edge("obs3", "observabilite", "passerelle", None, exit=(0.05, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")

d.text("note", 40, 695, 1000, 30,
       "Le panier est une écriture réversible ; la commande passe par l'orchestrator et l'approval du client.",
       size=14, italic=True, color="#475569")
