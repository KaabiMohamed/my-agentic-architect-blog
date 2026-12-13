"""PoC travel MCP server : architecture hexagonale en diagramme de composants C4."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "PoC travel MCP server : architecture hexagonale", 1240, 760,
                 name="PoC travel MCP server")

# Hors du serveur : qui appelle, qui approuve
c4.systeme(d, "agent", 12, 225, "Agent", "client MCP", externe=True, w=166, h=80)
c4.personne(d, "voyageur", 12, 435, "Voyageur", "app mobile", w=166, h=80)

c4.frontiere(d, "server", 235, 70, 990, 560, "travel-mcp-server, Spring Boot 3.5 et Spring AI 1.1", type_="Container")

# Adaptateurs d'entrée
c4.groupe(d, "in", 255, 170, 215, 380, "Adaptateurs d'entrée")
c4.composant(d, "mcp", 270, 215, "Adapter MCP", "Spring AI", "@McpTool · /mcp", w=185, h=100)
c4.composant(d, "sim", 270, 425, "Simulation d'approval", "Spring Boot", "REST hors MCP", w=185, h=100, size=14)

# Cœur hexagonal
c4.groupe(d, "core", 500, 110, 400, 415, "Cœur : sans Spring ni MCP")
c4.composant(d, "app", 520, 150, "Application", "Java", "TravelBookingService", w=160, h=245)
c4.composant(d, "p-offer", 740, 150, "OfferProvider", "Java", "port", w=140, h=75, size=14)
c4.composant(d, "p-idem", 740, 235, "IdempotencyStore", "Java", "port", w=140, h=75, size=13)
c4.composant(d, "p-appr", 740, 320, "ApprovalService", "Java", "port", w=140, h=75, size=14)
c4.composant(d, "domain", 520, 425, "Domaine", "Java", "BookingIntent · ErrorCode · Money", w=360, h=80)

# Adaptateurs de sortie
c4.groupe(d, "out", 960, 110, 250, 300, "Adaptateurs de sortie")
c4.composant(d, "a-offer", 980, 150, "SimulatedOfferProvider", "Java", "prod : agrégateur GDS / NDC", w=215, h=75, size=14)
c4.composant(d, "a-idem", 980, 235, "InMemoryIdempotencyStore", "Java", "prod : Postgres", w=215, h=75, size=13)
c4.composant(d, "a-appr", 980, 320, "SimulatedApprovalService", "Java", "prod : push · CIBA", w=215, h=75, size=14)

# Relations
c4.relation(d, "e-agent", "agent", "mcp", "appelle\ntools/call\n", "MCP", exit=(1, 0.5), entry=(0, 0.5),
            pos=(182, 212, 55))
c4.relation(d, "e-mcp", "mcp", "app", "appelle", exit=(1, 0.5), entry=(0, (265 - 150) / 245), pos=(464, 240, 55))
c4.relation(d, "e-app-dom", "app", "domain", "appelle", exit=(0.5, 1), entry=(160 / 360 / 2, 0),
            pos=(606, 402, 60))
for p in ("p-offer", "p-idem", "p-appr"):
    cy = d.boxes[p].cy
    c4.relation(d, f"e-app-{p}", "app", p, "appelle", exit=(1, (cy - 150) / 245), entry=(0, 0.5),
                pos=(686, cy - 22, 55))
for p, a in (("p-offer", "a-offer"), ("p-idem", "a-idem"), ("p-appr", "a-appr")):
    cy = d.boxes[p].cy
    c4.relation(d, f"e-{a}", a, p, "implémente", exit=(0, 0.5), entry=(1, 0.5), pos=(884, cy - 22, 75))
c4.relation(d, "e-voy", "voyageur", "sim", "approuve\n", "REST", exit=(1, 0.5), entry=(0, 0.5), pos=(182, 437, 55))
c4.relation(d, "e-sim", "sim", "a-appr", "appelle approve(key) · deny(key)", exit=(0.5, 1), entry=(0.5, 1),
            points=[(362.5, 590), (1087.5, 590)], pos=(560, 568, 300))

d.text("note", 25, 650, 1180, 26,
       "Aucun outil MCP n'approuve : l'accord arrive par le canal du voyageur.",
       size=14, italic=True, color="#475569")
c4.legende(d, 25, 700, largeur_case=150)
