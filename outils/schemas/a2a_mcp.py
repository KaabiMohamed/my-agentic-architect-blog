"""A2A entre agents, MCP entre un agent et ses outils : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "A2A entre agents, MCP entre un agent et ses outils", 1200, 600, name="A2A et MCP")

# Organisation A : l'assistant qui délègue
c4.frontiere(d, "orgA", 30, 80, 470, 380, "Organisation A", type_="Entreprise")
c4.container(d, "assistant", 145, 125, "Assistant", "application", "A2A client", agent=True, w=240, h=90)
c4.container(d, "agenda", 55, 340, "Agenda", "application", "outil", w=200, h=90)
c4.container(d, "politique", 275, 340, "Travel policy", "application", "outil", w=200, h=90)
c4.relation(d, "a1", "assistant", "agenda", "appelle l'outil", "MCP", exit=(0.3, 1), entry=(0.5, 0),
            points=[(217, 270), (155, 270)], pos=(162, 292, 120))
c4.relation(d, "a2", "assistant", "politique", "appelle l'outil", "MCP", exit=(0.7, 1), entry=(0.5, 0),
            points=[(313, 270), (375, 270)], pos=(382, 292, 115))

# Organisation B : l'agent distant, opaque
c4.frontiere(d, "orgB", 680, 80, 490, 380, "Organisation B : opaque", type_="Entreprise")
c4.container(d, "distant", 805, 125, "Remote agent", "application", "A2A server", agent=True, w=240, h=90)
c4.container(d, "dispo", 700, 340, "Availability", "application", "outil interne", w=145, h=90, size=14)
c4.container(d, "tarifs", 853, 340, "Pricing", "application", "outil interne", w=145, h=90, size=14)
c4.container(d, "billet", 1006, 340, "Ticketing", "application", "outil interne", w=145, h=90, size=14)
c4.relation(d, "b1", "distant", "dispo", "appelle l'outil", "MCP ou REST", exit=(0.3, 1), entry=(0.5, 0),
            points=[(877, 280), (772, 280)], pos=(700, 245, 170))
c4.relation(d, "b2", "distant", "tarifs", "appelle", exit=(0.5, 1), entry=(0.5, 0), pos=(930, 290, 70))
c4.relation(d, "b3", "distant", "billet", "appelle", exit=(0.7, 1), entry=(0.5, 0),
            points=[(973, 280), (1078, 280)], pos=(1010, 245, 70))

# A2A entre les deux
c4.relation(d, "m1", "assistant", "distant", "délègue une mission", "A2A", exit=(1, 0.35), entry=(0, 0.35),
            pos=(440, 128, 220))
c4.relation(d, "m2", "distant", "assistant", "renvoie task states et artifact", "A2A", reponse=True,
            exit=(0, 0.7), entry=(1, 0.7), pos=(408, 192, 280))

d.text("note", 30, 485, 1140, 30,
       "MCP délègue une fonction typée ; A2A délègue une mission à un agent qui raisonne, sans montrer ses outils.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 535, largeur_case=180)
