"""MCP server de la plateforme de voyage : diagramme de composants C4 (niveau 3)."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "MCP server", 1100, 800, name="C4 components")

c4.container(d, "gw", 435, 70, "API gateway", "Kong", externe=True, w=230, h=70)
c4.frontiere(d, "mcp", 60, 180, 980, 500, "MCP server", type_="Container : Spring AI")
c4.composant(d, "az", 410, 230, "Contrôle d'autorisation", "application", "portée du token délégué", w=280, size=14)
tools = [("t1", 110, "rechercherOffres", "tool"), ("t2", 430, "verifierPrix", "tool"),
         ("t3", 750, "reserver", "tool, exige une confirmation")]
for id, x, label, desc in tools:
    c4.composant(d, id, x, 390, label, "Spring AI", desc, w=240, h=90, size=15)
c4.composant(d, "cl", 150, 575, "Clients REST", "application", "tarification, réservation", w=280, h=85, size=14)
c4.composant(d, "au", 670, 575, "Journal d'audit", "application", w=280, h=85, size=14)

c4.relation(d, "gw-az", "gw", "az", "transmet les appels d'outils", "MCP / HTTPS", exit=(0.5, 1), entry=(0.5, 0),
            pos=(560, 152, 260))
pos_az = {"t1": (320, 330, 80), "t2": (560, 345, 80), "t3": (720, 330, 80)}
for id, x, label, desc in tools:
    c4.relation(d, f"az-{id}", "az", id, "autorise", exit=(0.5, 1), entry=(0.5, 0), pos=pos_az[id])
    # Les appels sortants partagent un tronc horizontal : chaque tool passe par les clients REST et par l'audit.
    c4.relation(d, f"{id}-cl", id, "cl", "appelle les services", exit=(0.5, 1), entry=(0.5, 0),
                points=[(x + 120, 525), (290, 525)], pos=(300, 545, 200))
    c4.relation(d, f"{id}-au", id, "au", "journalise l'appel", exit=(0.5, 1), entry=(0.5, 0),
                points=[(x + 120, 525), (810, 525)], pos=(820, 545, 200))

d.text("note", 40, 700, 1020, 24,
       "Autorisation et audit sont des composants transverses : chaque tool passe par eux.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 745, largeur_case=160)
