"""Rendre un agent rejouable : diagramme de composants C4."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "Agent rejouable : quatre interfaces et un simulation harness", 1140, 760,
                 name="Simulation harness")

c4.frontiere(d, "agent", 30, 80, 1080, 360, "Agent", type_="Container")
c4.composant(d, "coeur", 60, 130, "Orchestration core", "application",
             "single-threaded ; aucun appel direct au monde extérieur", w=1020, h=80)

interfaces = [
    ("llm", "LlmClient", "Prod : vrai modèle\nTest : replayer"),
    ("tools", "ToolGateway", "Prod : vraies API\nTest : fault injection"),
    ("clock", "Clock", "Prod : horloge réelle\nTest : ticks"),
    ("random", "Random", "Prod : aléa réel\nTest : seed fixe"),
]
for i, (id, nom, desc) in enumerate(interfaces):
    x = 60 + i * 265
    c4.composant(d, id, x, 300, nom, "application", w=225, h=110, size=16)
    d.boxes[id].sub += "\n" + desc
    rx = (x + 112.5 - 60) / 1020
    c4.relation(d, f"c-{id}", "coeur", id, "appelle", exit=(rx, 1), entry=(0.5, 0), pos=(x + 120, 240, 80))

c4.container(d, "banc", 60, 520, "Simulation harness", "application",
             "une seed = un scénario rejouable ; log par tick ; vérification des invariants", w=1020, h=80)
for i, (id, *_r) in enumerate(interfaces):
    x = 60 + i * 265
    rx = (x + 112.5 - 60) / 1020
    c4.relation(d, f"b-{id}", "banc", id, "pilote en test", exit=(rx, 0), entry=(0.5, 1), pos=(x + 120, 465, 110))

d.text("note", 30, 625, 1080, 30,
       "En production, le core reçoit les vraies implémentations ; en test, le harness lui branche les versions simulées.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 680, largeur_case=150)
