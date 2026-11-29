from schemas import Diagram

d = Diagram("Intégrer un MCP server aux systèmes existants", 1080, 720, name="Intégration MCP server")

# Gauche : qui appelle, qui authentifie, qui approuve
d.box("idp", 40, 120, 170, 56, "Identity provider", kind="externe", size=14, sub="OAuth 2.1 / OIDC")
d.box("agent", 40, 300, 170, 70, "Agent", kind="agent", sub="MCP client")
d.box("client", 40, 500, 170, 64, "Voyageur / client", kind="humain", size=14, sub="app mobile")

# Centre : le MCP server
d.frame("server", 250, 85, 470, 570, "MCP server · Java, Spring AI", kind="systeme")
d.box("transport", 275, 130, 420, 56, "Transport et sécurité", kind="service", size=14,
      sub="Streamable HTTP · OAuth2 resource server · scope par outil")
d.box("handlers", 275, 215, 420, 56, "Tool handlers", kind="outil", size=14,
      sub="validation du schéma · règles métier · catalogue d'erreurs")
d.box("approval", 275, 305, 130, 80, "Approval service", kind="humain", size=13, sub="push · CIBA")
d.box("idem", 420, 305, 130, 80, "Idempotency store", kind="donnees", shape="cylinder", size=13, sub="Postgres")
d.box("cache", 565, 305, 130, 80, "Search cache", kind="donnees", shape="cylinder", size=13, sub="Redis · TTL court")
d.box("orch", 275, 420, 420, 60, "Orchestrator (écritures)", kind="agent", size=14,
      sub="Temporal · saga · workflowId = idempotency key")
d.box("adapters", 275, 510, 420, 60, "Adapters (anti-corruption layer)", kind="service", size=14,
      sub="un par backend · timeout · circuit breaker · retries bornés")
d.text("otel", 275, 600, 420, 40, "OpenTelemetry : une seule trace, de l'appel MCP\njusqu'au backend, avec l'identité du voyageur",
       size=12, color="#4338ca", align="center")

# Droite : les systèmes existants
d.frame("backends", 760, 85, 290, 570, "Systèmes existants", kind="zone")
backends = [
    ("gds", "Agrégateur GDS / NDC", "voyage · shopping, pricing"),
    ("pnr", "Booking et ticketing", "voyage · PNR"),
    ("catalog", "Search et catalogue", "e-commerce · index, stock"),
    ("cart", "Cart service", "e-commerce · panier versionné"),
    ("oms", "OMS", "e-commerce · commandes"),
    ("psp", "PSP", "commun · paiement"),
]
for i, (id, label, sub) in enumerate(backends):
    y = 128 + i * 82
    d.box(id, 780, y, 250, 58, label, kind="externe", size=14, sub=sub)
    d.edge(f"a-{id}", "adapters", id, exit=(1, 0.6), entry=(0, 0.5), points=[(740, 546), (740, y + 29)])

# Flux
d.edge("e-idp", "idp", "transport", "JWKS", exit=(1, 0.43), entry=(0, 0.25), dashed=True, offset=(0, -12))
d.edge("e-agent", "agent", "transport", "tools/call", exit=(1, 0.5), entry=(0, 0.75), points=[(240, 335), (240, 172)], at=-0.2)
d.edge("e-t-h", "transport", "handlers", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e-h-a", "handlers", "approval", exit=(0.155, 1), entry=(0.5, 0))
d.edge("e-h-i", "handlers", "idem", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e-h-c", "handlers", "cache", exit=(0.845, 1), entry=(0.5, 0))
d.edge("e-h-o", "handlers", "orch", exit=(0.326, 1), entry=(0.326, 0))
d.edge("e-h-r", "handlers", "adapters", "lectures", exit=(1, 0.5), entry=(1, 0.2), points=[(712, 243), (712, 522)], at=0.1)
d.edge("e-o-a", "orch", "adapters", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e-push", "approval", "client", "push\napprouve", exit=(0, 0.5), entry=(1, 0.3), points=[(232, 345), (232, 519)], color="#db2777", start_arrow="block", at=0.3)

d.text("note", 40, 675, 1000, 30,
       "Le MCP server n'a pas de logique métier propre : il traduit, protège et orchestre. Les règles restent dans les systèmes existants.",
       size=14, italic=True, color="#475569")
