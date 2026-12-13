"""Assistant de voyage IA : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Plateforme de voyage agent-ready", 1380, 790, name="C4 containers")

c4.systeme(d, "assistant", 20, 330, "Assistant IA externe", externe=True, w=180, h=90)

c4.frontiere(d, "plateforme", 260, 90, 1100, 590, "Plateforme de voyage agent-ready")
c4.container(d, "passerelle", 300, 320, "API gateway", "application", "authN, scopes, rate limiting",
             w=190, h=110)
c4.container(d, "exposition", 600, 320, "Agent interface", "application", "MCP server, A2A server, tool registry",
             w=200, h=110)
c4.container(d, "orchestrateur", 880, 320, "Orchestrator", "application", "durable workflow, saga, recovery",
             w=190, h=110)
c4.base(d, "cache", 600, 130, "Search cache", "application", "protège le look-to-book", w=200, h=120)

services = [("recherche", "Search"), ("tarification", "Pricing"), ("reservation", "Booking"),
            ("paiement", "Payment"), ("servicing", "Servicing")]
for i, (id_, nom) in enumerate(services):
    y = 110 + i * 78
    c4.container(d, id_, 1160, y, nom, "application", w=180, h=60, size=14)
    c4.relation(d, f"o-{id_}", "orchestrateur", id_, "appelle", exit=(1, 0.5), entry=(0, 0.5),
                points=[(1110, 375), (1110, y + 30)] if y + 30 != 375 else [],
                pos=(1116, y + 7, 44))
c4.base(d, "reference", 1160, 550, "Systems of record", "application", "inventory, fares, PNR", w=180, h=125)

c4.relation(d, "a-p", "assistant", "passerelle", "appelle\nles outils\n", "MCP, A2A",
            exit=(1, 0.5), entry=(0, 0.5), pos=(203, 318, 90))
c4.relation(d, "p-e", "passerelle", "exposition", "transmet l'appel\nauthentifié", exit=(1, 0.5), entry=(0, 0.5),
            pos=(497, 322, 100))
c4.relation(d, "e-o", "exposition", "orchestrateur", "confie les\nécritures", exit=(1, 0.5), entry=(0, 0.5),
            pos=(808, 322, 70))
c4.relation(d, "e-c", "exposition", "cache", "lit d'abord\n(read-first)", reponse=True, exit=(0.5, 0), entry=(0.5, 1),
            pos=(708, 272, 100))
c4.relation(d, "s-r", "servicing", "reference", "s'appuie sur la\nsource de vérité", exit=(0.5, 1), entry=(0.5, 0),
            pos=(1135, 516, 110))

c4.container(d, "observabilite", 300, 540, "Observabilité et gouvernance", "application",
             "tracing end-to-end · audit · evals · coût des tokens et des tool calls", w=750, h=90)
for src, cx in (("passerelle", 395), ("exposition", 700), ("orchestrateur", 975)):
    c4.relation(d, f"obs-{src}", src, "observabilite", "émet traces\net audit", exit=(0.5, 1),
                entry=((cx - 300) / 750, 0), pos=(cx + 8, 462, 90))

d.text("note", 30, 702, 1320, 26,
       "L'agent interface expose des capacités métier, pas un miroir des API ; les écritures passent par l'orchestrator.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 740, largeur_case=150)
