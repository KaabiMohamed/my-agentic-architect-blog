from schemas import Diagram

d = Diagram("Un seul MCP server, deux façons de le servir", 1080, 640, name="Généraliste ou agent dédié")

d.frame("gen", 40, 85, 300, 225, "IA généraliste", kind="zone")
d.box("assistant", 65, 130, 250, 70, "Assistant généraliste", kind="externe", size=15, sub="prompt et modèle\nhors de ton contrôle")
d.box("user1", 65, 225, 250, 60, "Client", kind="humain", size=14, sub="dans son assistant habituel")

d.frame("ded", 40, 340, 300, 225, "Agent dédié", kind="zone")
d.box("agent", 65, 385, 250, 70, "Agent du marchand", kind="agent", size=15, sub="prompt, modèle, UI, evals\nsous ton contrôle")
d.box("user2", 65, 480, 250, 60, "Client", kind="humain", size=14, sub="sur ton site ou ton app")

d.frame("plateforme", 430, 85, 610, 480, "Ta plateforme", kind="systeme")
d.box("mcp", 470, 200, 260, 120, "MCP server", kind="outil", size=16,
      sub="tool contracts + garde-fous\nguidage dans les réponses :\nfacets, relaxations, hints")
d.box("a2a", 470, 400, 260, 70, "A2A server", kind="agent", size=15, sub="délégation d'une mission entière")
d.box("backends", 800, 225, 210, 70, "Systèmes existants", kind="donnees", shape="cylinder", size=14, sub="catalogue, panier, OMS")

d.edge("g1", "user1", "assistant", exit=(0.5, 0), entry=(0.5, 1), start_arrow="block")
d.edge("g2", "assistant", "mcp", "tools/call", exit=(1, 0.5), entry=(0, 0.3), points=[(390, 165), (390, 236)], at=0.2, offset=(0, -12))
d.edge("d1", "user2", "agent", exit=(0.5, 0), entry=(0.5, 1), start_arrow="block")
d.edge("d2", "agent", "mcp", "tools/call", exit=(1, 0.3), entry=(0, 0.7), points=[(400, 406), (400, 284)], at=-0.1, offset=(0, 0))
d.edge("d3", "a2a", "agent", "exécute la mission", exit=(0, 0.75), entry=(1, 0.97), dashed=True, at=0.0, offset=(0, 14))
d.edge("g3", "assistant", "a2a", "variante :\nmission A2A", exit=(1, 0.85), entry=(0, 0.3), points=[(445, 189.5), (445, 421)],
       dashed=True, color="#4f46e5", at=0.35, offset=(-2, 0))
d.edge("m1", "mcp", "backends", exit=(1, 0.5), entry=(0, 0.5))

d.text("note", 40, 585, 1000, 50,
       "Les tool contracts sont l'actif : construits une fois, servis aux deux. Moins tu contrôles le client,\n"
       "plus le guidage doit vivre dans les réponses du serveur.",
       size=14, italic=True, color="#475569")
