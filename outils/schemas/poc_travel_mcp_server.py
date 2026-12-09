from schemas import Diagram, MUTED

d = Diagram("PoC travel MCP server : architecture hexagonale", 1130, 680, name="PoC travel MCP server")

# Hors du serveur : qui appelle, qui approuve
d.box("agent", 30, 235, 150, 70, "Agent", kind="agent", sub="MCP client")
d.box("voyageur", 30, 435, 150, 70, "Voyageur", kind="humain", sub="app mobile")

d.frame("server", 240, 60, 860, 545, "travel-mcp-server · Spring Boot 3.5 · Spring AI 1.1", kind="systeme")

# Adaptateurs d'entrée
d.text("t-in", 265, 180, 190, 24, "Adaptateurs d'entrée", size=13, bold=True, color=MUTED)
d.box("mcp", 265, 215, 190, 110, "Adapter MCP", kind="outil", size=14, sub="@McpTool · /mcp")
d.box("sim", 265, 430, 190, 80, "Simulation d'approval", kind="humain", size=13, sub="REST hors MCP")

# Cœur hexagonal
d.frame("core", 490, 100, 355, 410, "Cœur : sans Spring ni MCP", kind="zone")
d.box("app", 510, 140, 160, 250, "Application", kind="agent", size=14, sub="TravelBookingService")
d.box("p-offer", 705, 140, 125, 60, "OfferProvider", kind="service", size=12, sub="port")
d.box("p-idem", 705, 245, 125, 60, "IdempotencyStore", kind="service", size=12, sub="port")
d.box("p-appr", 705, 340, 125, 60, "ApprovalService", kind="service", size=12, sub="port")
d.box("domain", 510, 420, 320, 70, "Domaine", kind="note", size=14, sub="BookingIntent · ErrorCode · Money")

# Adaptateurs de sortie
d.text("t-out", 880, 100, 205, 24, "Adaptateurs de sortie", size=13, bold=True, color=MUTED)
d.box("a-offer", 880, 130, 205, 80, "SimulatedOfferProvider", kind="externe", size=13, sub="prod : agrégateur GDS / NDC")
d.box("a-idem", 880, 235, 205, 80, "InMemoryIdempotencyStore", kind="donnees", shape="cylinder", size=13, sub="prod : Postgres")
d.box("a-appr", 880, 330, 205, 80, "SimulatedApprovalService", kind="humain", size=13, sub="prod : push · CIBA")

# Flux
d.edge("e-agent", "agent", "mcp", "tools/call", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e-mcp", "mcp", "app", exit=(1, 0.5), entry=(0, 0.52))
d.edge("e-app-dom", "app", "domain", exit=(0.5, 1), entry=(0.25, 0))
for p in ("p-offer", "p-idem", "p-appr"):
    d.edge(f"e-app-{p}", "app", p, exit=(1, (d.boxes[p].cy - 140) / 250), entry=(0, 0.5))
for p, a in (("p-offer", "a-offer"), ("p-idem", "a-idem"), ("p-appr", "a-appr")):
    d.edge(f"e-{a}", a, p, exit=(0, 0.5), entry=(1, 0.5), dashed=True, arrow="open")
d.edge("e-voy", "voyageur", "sim", "approuve", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14), color="#db2777")
d.edge("e-sim", "sim", "a-appr", "approve(key) · deny(key)", exit=(0.5, 1), entry=(0.5, 1),
       points=[(360, 560), (982, 560)], color="#db2777", offset=(0, -12))

d.text("legend", 40, 620, 1040, 24,
       "Flèche pleine : appel. Flèche pointillée : l'adaptateur implémente le port. Aucun outil MCP n'approuve : l'accord arrive par le canal du voyageur.",
       size=13, italic=True, color=MUTED)
