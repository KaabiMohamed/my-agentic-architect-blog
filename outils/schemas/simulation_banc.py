from schemas import Diagram

d = Diagram("Rendre un agent rejouable : quatre interfaces et un simulation harness", 1080, 580, name="Simulation harness")

d.box("coeur", 60, 90, 950, 70, "Orchestration core de l'agent", kind="agent",
      sub="single-threaded · aucun appel direct au monde extérieur")

interfaces = [
    ("llm", "LlmClient", "Prod : vrai modèle\nTest : replayer"),
    ("tools", "ToolGateway", "Prod : vraies API\nTest : fault injection"),
    ("clock", "Clock", "Prod : horloge réelle\nTest : ticks"),
    ("random", "Random", "Prod : aléa réel\nTest : seed fixe"),
]
for i, (id, label, sub) in enumerate(interfaces):
    x = 60 + i * 250
    d.box(id, x, 240, 200, 96, label, kind="service", sub=sub, size=16)
    rx = (x + 100 - 60) / 950
    d.edge(f"c-{id}", "coeur", id, "appelle" if i == 0 else None, exit=(rx, 1), entry=(0.5, 0))
    d.edge(f"b-{id}", "banc", id, "pilote en test" if i == 0 else None, exit=(rx, 0), entry=(0.5, 1), dashed=True)

d.box("banc", 60, 420, 950, 80, "Simulation harness", kind="outil",
      sub="une seed = un scénario rejouable · log par tick · vérification des invariants")

d.text("note", 60, 525, 950, 30,
       "En production, le core reçoit les vraies implémentations ; en test, le harness lui branche les versions simulées.",
       size=14, italic=True, color="#475569")
