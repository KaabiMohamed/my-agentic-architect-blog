"""Intégrer un MCP server aux systèmes existants : diagramme de composants C4."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "Intégrer un MCP server aux systèmes existants", 1390, 960,
                 name="Intégration MCP server")

# Gauche : qui appelle, qui authentifie, qui approuve
c4.systeme(d, "idp", 30, 125, "Identity provider", "OAuth 2.1 / OIDC", externe=True, w=200, h=90)
c4.container(d, "agent", 30, 335, "Agent", "application", "MCP client", agent=True, w=200, h=90)
c4.personne(d, "client", 30, 590, "Voyageur / client", "app mobile", w=200, h=80, size=14)

# Centre : le MCP server et ses composants
c4.frontiere(d, "server", 270, 80, 600, 650, "MCP server", type_="Container : Java, Spring AI")
c4.composant(d, "transport", 300, 125, "Transport et sécurité", "Spring AI",
             "Streamable HTTP · OAuth2 resource server · scope par outil", w=540, h=90, size=14)
c4.composant(d, "handlers", 300, 265, "Tool handlers", "Java",
             "validation du schéma · règles métier · catalogue d'erreurs", w=540, h=90, size=14)
c4.composant(d, "approval", 300, 425, "Approval service", "Java", "push · CIBA", w=200, h=105, size=14)
c4.composant(d, "orch", 520, 425, "Orchestrator (écritures)", "Temporal", "saga · workflowId = idempotency key",
             w=200, h=105, size=14)
c4.composant(d, "adapters", 300, 590, "Adapters (anti-corruption layer)", "Resilience4j",
             "un par backend · timeout · circuit breaker · retries bornés", w=540, h=95, size=14)

# Stockages utilisés par le serveur
c4.base(d, "idem", 950, 220, "Idempotency store", "PostgreSQL", w=155, h=110, size=14)
c4.base(d, "cache", 950, 410, "Search cache", "Redis", "TTL court", w=155, h=120, size=14)

# Droite : les systèmes existants
backends = [
    ("gds", "Agrégateur GDS / NDC", "voyage · shopping, pricing"),
    ("pnr", "Booking et ticketing", "voyage · PNR"),
    ("catalog", "Search et catalogue", "e-commerce · index, stock"),
    ("cart", "Cart service", "e-commerce · panier versionné"),
    ("oms", "OMS", "e-commerce · commandes"),
    ("psp", "PSP", "commun · paiement"),
]
for i, (id, label, sub) in enumerate(backends):
    y = 95 + i * 105
    c4.systeme(d, id, 1175, y, label, sub, externe=True, w=195, h=85, size=14)
    c4.relation(d, f"a-{id}", "adapters", id, "appelle", exit=(1, 0.5), entry=(0, 0.5),
                points=[(1122, 637), (1122, y + 42.5)], pos=(1124, y + 20, 55))

# Flux
c4.relation(d, "e-agent", "agent", "transport", "appelle\ntools/call", "Streamable HTTP",
            exit=(1, 0.5), entry=(0, 0.75), points=[(255, 380), (255, 192.5)], pos=(30, 282, 200))
c4.relation(d, "e-idp", "transport", "idp", "récupère les clés JWKS", "HTTPS", reponse=True,
            exit=(0, 0.3), entry=(1, (152 - 125) / 90), pos=(30, 225, 220))
c4.relation(d, "e-t-h", "transport", "handlers", "transmet l'appel autorisé", exit=(0.5, 1), entry=(0.5, 0),
            pos=(578, 230, 220))
c4.relation(d, "e-h-a", "handlers", "approval", "demande l'approval", exit=(400 / 540, 1), entry=(0.5, 0),
            points=[(400, 355)], pos=(405, 380, 140))
c4.relation(d, "e-h-o", "handlers", "orch", "lance les écritures", exit=(320 / 540, 1), entry=(0.5, 0),
            pos=(625, 380, 140))
c4.relation(d, "e-h-r", "handlers", "adapters", "appelle pour\nles lectures", exit=(520 / 540, 1),
            entry=(520 / 540, 0), pos=(728, 445, 90))
c4.relation(d, "e-o-a", "orch", "adapters", "exécute la saga", exit=(0.5, 1), entry=(320 / 540, 0), pos=(625, 550, 120))
c4.relation(d, "e-h-i", "handlers", "idem", "enregistre\nl'intention", "SQL", exit=(1, 0.35), entry=(0, (296.5 - 220) / 110),
            pos=(845, 250, 100))
c4.relation(d, "e-h-c", "handlers", "cache", "met en cache\nles recherches", exit=(1, 0.75), entry=(0.25, 0),
            points=[(988.75, 332.5)], pos=(996, 346, 110))
c4.relation(d, "e-push", "approval", "client", "envoie la demande\nd'approval", "push, CIBA",
            exit=(0, 0.35), entry=(1, 0.25), points=[(245, 461.75), (245, 610)], pos=(30, 525, 200))
c4.relation(d, "e-ok", "client", "approval", "approuve", exit=(1, 0.75), entry=(0, 0.8),
            points=[(262, 650), (262, 509)], pos=(30, 680, 200))

c4.annotation(d, "otel", 270, 755, 600, 56, "OpenTelemetry : une seule trace, de l'appel MCP jusqu'au backend",
              "avec l'identité du voyageur")

d.text("note", 30, 835, 1340, 30,
       "Le MCP server n'a pas de logique métier propre : il traduit, protège et orchestre. Les règles restent dans les systèmes existants.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 890, largeur_case=150)
