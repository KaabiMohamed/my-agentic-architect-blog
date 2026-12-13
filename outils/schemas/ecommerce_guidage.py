"""Guider la conversation avec les facets : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Guider la conversation avec les facets", 1100, 820, name="Guidage par les facets")

c4.personne(d, "client", 60, 80, "Client", w=200, h=80)
c4.container(d, "agent", 400, 80, "Agent", "application", "formule, ne choisit pas seul", agent=True, w=240, h=80)
c4.container(d, "outil", 780, 80, "search_products", "application", "moteur déterministe", w=200, h=80)
for e in ("client", "agent", "outil"):
    c4.ligne_de_vie(d, e, 590)

c4.message(d, "m1", "client", "agent", 205, "demande « des chaussures de trail »", n=1)
c4.message(d, "m2", "agent", "outil", 255, "appelle search(query: « chaussures trail »)", "MCP", n=2)
c4.message(d, "m3", "outil", "agent", 320, "renvoie 26 résultats + facets\nsuggestedClarification : terrain", n=3,
           reponse=True, decalage=-16)
c4.message(d, "m4", "agent", "client", 370, "demande « Montagne ou chemin ? Quelle pointure ? »", n=4)
c4.message(d, "m5", "client", "agent", 420, "répond « montagne, 42 »", n=5, reponse=True)
c4.message(d, "m6", "agent", "outil", 470, "relance search(…, terrain: montagne, size: 42)", "MCP", n=6)
c4.message(d, "m7", "outil", "agent", 520, "renvoie 6 résultats", n=7, reponse=True)
c4.message(d, "m8", "agent", "client", 570, "compare les 3 meilleurs, avec leurs écarts", n=8)

c4.annotation(d, "facets", 560, 610, 500, 62, "Facets renvoyées en 3",
              "terrain : montagne 15 · chemin 11 · size : 41 · 42 · 43")

d.text("note", 40, 690, 1020, 50,
       "Le serveur choisit la facet la plus discriminante ; le modèle formule la question.\n"
       "Le choix est déterministe et testable, la formulation reste naturelle.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 760, largeur_case=150)
