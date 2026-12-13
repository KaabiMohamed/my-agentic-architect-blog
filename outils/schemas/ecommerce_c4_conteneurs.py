"""Assistant e-commerce IA : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Plateforme e-commerce agent-ready", 1380, 870, name="C4 containers e-commerce")

c4.systeme(d, "assistant", 30, 300, "Assistant IA externe", "assistant généraliste ou agent maison",
           externe=True, w=180, h=120, size=14)

c4.frontiere(d, "plateforme", 260, 80, 1090, 660, "Plateforme e-commerce agent-ready")

c4.container(d, "passerelle", 300, 300, "API gateway", "application", "authN, scopes, rate limiting",
             w=180, h=120)
c4.container(d, "exposition", 570, 300, "Agent interface", "application",
             "MCP server, A2A server, tool registry", w=200, h=120)
c4.container(d, "orchestrateur", 860, 300, "Orchestrator", "application", "durable workflow, saga, recovery",
             w=180, h=120)
c4.base(d, "index", 860, 115, "Search index", "application", "catalogue indexé", w=180, h=125)

services = [("catalogue", "Catalogue"), ("cart", "Cart"), ("payment", "Payment"),
            ("orders", "Orders (OMS)"), ("returns", "Returns")]
for i, (id, label) in enumerate(services):
    y = 110 + i * 88
    c4.container(d, id, 1130, y, label, "application", w=190, h=72, size=14)
    c4.relation(d, f"o-{id}", "orchestrateur", id, "appelle", exit=(1, 0.5), entry=(0, 0.5),
                points=[(1070, 360), (1070, y + 36)], pos=(1077, y + 14, 50))

c4.base(d, "reference", 1130, 600, "Systems of record", "application", "PIM, WMS, OMS", w=190, h=120)
c4.container(d, "observabilite", 300, 580, "Observabilité et gouvernance", "application",
             "tracing end-to-end · audit · evals · coût des tokens et des tool calls", w=740, h=100)

c4.relation(d, "a-p", "assistant", "passerelle", "appelle\nles outils\n", "MCP, A2A",
            exit=(1, 0.5), entry=(0, 0.5), pos=(214, 292, 84))
c4.relation(d, "p-e", "passerelle", "exposition", "transmet\nles appels\nautorisés", exit=(1, 0.5), entry=(0, 0.5),
            pos=(486, 292, 80))
c4.relation(d, "e-o", "exposition", "orchestrateur", "lance les\nécritures\nengageantes", exit=(1, 0.5),
            entry=(0, 0.5), pos=(774, 292, 84))
c4.relation(d, "e-c", "exposition", "index", "lit d'abord (read-first)", reponse=True, exit=(0.5, 0), entry=(0, 0.5),
            points=[(670, 177)], pos=(678, 150, 170))
c4.relation(d, "s-r", "returns", "reference", "lit et écrit la\nsource de vérité", exit=(0.5, 1), entry=(0.5, 0),
            pos=(1232, 552, 110))
for i, (src, rx) in enumerate((("passerelle", 390), ("exposition", 670), ("orchestrateur", 950))):
    c4.relation(d, f"obs{i + 1}", src, "observabilite", "trace et audite", exit=(0.5, 1),
                entry=((rx - 300) / 740, 0), pos=(rx + 8, 480, 120))

d.text("note", 30, 755, 1300, 30,
       "Le panier est une écriture réversible ; la commande passe par l'orchestrator et l'approval du client.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 805, largeur_case=160)
