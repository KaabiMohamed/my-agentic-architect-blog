"""Plateforme de voyage : diagramme de containers C4 (niveau 2)."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Plateforme de voyage", 1400, 950, name="C4 containers")

c4.personne(d, "v", 20, 180, "Voyageur", w=160, h=80)
c4.systeme(d, "a", 20, 400, "Assistant IA externe", externe=True, w=160, h=90, size=14)
c4.systeme(d, "g", 1130, 25, "GDS et compagnies", externe=True, w=210, h=80, size=14)

c4.frontiere(d, "pl", 290, 140, 1090, 690, "Plateforme de voyage")
c4.container(d, "web", 330, 180, "Application web", "React", w=190, h=80, size=14)
c4.container(d, "gw", 330, 395, "API gateway", "Kong", "authentification, quotas", w=190, size=14)
c4.container(d, "mcp", 650, 395, "MCP server", "Spring AI", "expose les outils aux agents", w=200, size=14)
c4.container(d, "pr", 900, 190, "Tarification", "Spring Boot", w=190, h=80, size=14)
c4.container(d, "bk", 900, 560, "Réservation", "Spring Boot", w=190, h=80, size=14)
c4.base(d, "c", 1200, 175, "Cache des offres", "Redis", w=160, h=110, size=14)
c4.base(d, "db", 1200, 545, "Base des PNR", "PostgreSQL", w=160, h=110, size=14)
c4.base(d, "k", 900, 705, "Bus d'événements", "Kafka", w=190, h=110, size=14)

c4.relation(d, "vw", "v", "web", "recherche\net réserve", "HTTPS", exit=(1, 0.5), entry=(0, 0.5),
            pos=(188, 160, 100))
c4.relation(d, "wg", "web", "gw", "appelle l'API", "HTTPS", exit=(0.5, 1), entry=(0.5, 0), pos=(432, 315, 150))
c4.relation(d, "ag", "a", "gw", "appelle les\noutils [MCP /\nHTTPS + OAuth2]", exit=(1, 0.5), entry=(0, 0.5),
            pos=(184, 378, 104))
c4.relation(d, "gm", "gw", "mcp", "relaie les appels\nd'outils\n", "MCP / HTTPS", exit=(1, 0.5), entry=(0, 0.5),
            pos=(526, 365, 120))
c4.relation(d, "mp", "mcp", "pr", "demande le prix\n", "REST", exit=(1, 0.25), entry=(0, 0.5),
            points=[(880, 420), (880, 230)], pos=(770, 290, 105))
c4.relation(d, "mb", "mcp", "bk", "crée la\nréservation\n", "REST", exit=(1, 0.75), entry=(0, 0.5),
            points=[(880, 470), (880, 600)], pos=(770, 505, 105))
c4.relation(d, "pc", "pr", "c", "met en cache\nles offres\n", "Redis", exit=(1, 0.5), entry=(0, 0.5),
            pos=(1097, 240, 105))
c4.relation(d, "pg", "pr", "g", "interroge les\noffres\n", "NDC", exit=(0.5, 0), entry=(0, 0.5),
            points=[(995, 65)], pos=(1005, 72, 120))
c4.relation(d, "bd", "bk", "db", "écrit les\nPNR\n", "SQL", exit=(1, 0.5), entry=(0, 0.5), pos=(1097, 610, 105))
c4.relation(d, "bkk", "bk", "k", "publie\nReservationConfirmee", "Kafka", exit=(0.5, 1), entry=(0.5, 0),
            pos=(1005, 655, 190))

d.text("note", 20, 845, 1360, 24,
       "Chaque container s'exécute ou stocke des données à part ; chaque flèche porte son protocole.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 890, largeur_case=150)
