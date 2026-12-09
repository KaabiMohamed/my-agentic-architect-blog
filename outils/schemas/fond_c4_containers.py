from schemas import Diagram

d = Diagram("Plateforme de voyage · C4 niveau 2 : containers", 1200, 800, name="C4 containers")

d.box("v", 30, 140, 150, 80, "Voyageur", kind="humain", sub="personne")
d.box("a", 30, 350, 150, 80, "Assistant IA\nexterne", kind="externe", size=14)
d.frame("pl", 280, 80, 790, 650, "Plateforme de voyage", kind="systeme")
d.box("g", 1090, 110, 100, 80, "GDS et\ncompagnies", kind="externe", size=13)

d.box("web", 300, 140, 160, 80, "Application web", kind="service", size=14, sub="React")
d.box("gw", 300, 340, 160, 100, "API gateway", kind="service", size=14, sub="Kong\nauthentification,\nquotas")
d.box("mcp", 490, 340, 180, 100, "MCP server", kind="agent", size=14, sub="Spring AI\nexpose les outils\naux agents")
d.box("pr", 720, 200, 170, 70, "Tarification", kind="service", size=14, sub="Spring Boot")
d.box("bk", 720, 470, 170, 70, "Réservation", kind="service", size=14, sub="Spring Boot")
d.box("c", 915, 195, 135, 80, "Cache des offres", kind="donnees", shape="cylinder", size=13, sub="Redis")
d.box("db", 915, 465, 135, 80, "Base des PNR", kind="donnees", shape="cylinder", size=13, sub="PostgreSQL")
d.box("k", 720, 625, 170, 80, "Bus d'événements", kind="donnees", shape="cylinder", size=13, sub="Kafka")

d.edge("vw", "v", "web", "HTTPS", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("wg", "web", "gw", exit=(0.5, 1), entry=(0.5, 0))
d.edge("ag", "a", "gw", "MCP / HTTPS\n+ OAuth2", exit=(1, 0.5), entry=(0, 0.5), offset=(-6, -26))
d.edge("gm", "gw", "mcp", exit=(1, 0.5), entry=(0, 0.5))
d.edge("mp", "mcp", "pr", "REST", exit=(1, 0.25), entry=(0, 0.5), points=[(695, 365), (695, 235)])
d.edge("mb", "mcp", "bk", "REST", exit=(1, 0.75), entry=(0, 0.5), points=[(695, 415), (695, 505)])
d.edge("pc", "pr", "c", exit=(1, 0.5), entry=(0, 0.5))
d.edge("pg", "pr", "g", "NDC", exit=(0.5, 0), entry=(0, 0.5), points=[(805, 150)], at=0.3, offset=(0, -12))
d.edge("bd", "bk", "db", exit=(1, 0.5), entry=(0, 0.5))
d.edge("bkk", "bk", "k", "publie\nReservationConfirmee", exit=(0.5, 1), entry=(0.5, 0), offset=(-92, 0))

d.text("note", 40, 752, 1120, 24,
       "Chaque container s'exécute ou stocke des données à part ; chaque flèche porte son protocole.",
       size=14, italic=True, color="#475569")
