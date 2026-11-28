from schemas import Diagram

d = Diagram("Rendre un agent rejouable : quatre interfaces et un banc", 1080, 580, name="Banc de simulation")

d.box("coeur", 60, 90, 950, 70, "Cœur d'orchestration de l'agent", kind="agent",
      sub="un seul fil · aucun appel direct au monde extérieur")

interfaces = [
    ("llm", "LlmClient", "Prod : vrai modèle\nTest : rejoueur"),
    ("tools", "ToolGateway", "Prod : vraies API\nTest : pannes semées"),
    ("clock", "Clock", "Prod : horloge réelle\nTest : ticks"),
    ("random", "Random", "Prod : aléa réel\nTest : graine fixe"),
]
for i, (id, label, sub) in enumerate(interfaces):
    x = 60 + i * 250
    d.box(id, x, 240, 200, 96, label, kind="service", sub=sub, size=16)
    rx = (x + 100 - 60) / 950
    d.edge(f"c-{id}", "coeur", id, "appelle" if i == 0 else None, exit=(rx, 1), entry=(0.5, 0))
    d.edge(f"b-{id}", "banc", id, "pilote en test" if i == 0 else None, exit=(rx, 0), entry=(0.5, 1), dashed=True)

d.box("banc", 60, 420, 950, 80, "Banc de simulation", kind="outil",
      sub="une graine = un scénario rejouable · journal par tick · vérification des invariants")

d.text("note", 60, 525, 950, 30,
       "En production, le cœur reçoit les vraies implémentations ; en test, le banc lui branche les versions contrôlées.",
       size=14, italic=True, color="#475569")
