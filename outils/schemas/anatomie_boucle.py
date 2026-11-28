from schemas import Diagram

d = Diagram("La boucle d'un agent (agent loop)", 1080, 590, name="Agent loop")

d.box("user", 40, 255, 140, 60, "Utilisateur", kind="humain")
d.frame("session", 240, 80, 800, 440, "Session : un conteneur", kind="zone")

d.box("modele", 330, 110, 200, 70, "Modèle (LLM)", kind="accent")
d.box("harnais", 330, 250, 200, 70, "Harness", kind="agent", sub="boucle, historique")
d.box("controle", 610, 250, 180, 70, "Permissions", kind="risque", sub="modes, règles, hooks")
d.box("outils", 850, 190, 150, 60, "Outils locaux", kind="outil", sub="shell, fichiers")
d.box("mcp", 850, 320, 150, 60, "Serveurs MCP", kind="outil", sub="GitHub, Brin…")
d.box("contexte", 610, 400, 180, 80, "Contexte", kind="donnees", sub="conversation + résultats", shape="cylinder")

d.edge("e-msg", "user", "harnais", "message", exit=(1, 0.3), entry=(0, 0.33))
d.edge("e-rep", "harnais", "user", "réponse finale", exit=(0, 0.7), entry=(1, 0.73), dashed=True, offset=(0, 4))
d.edge("e1", "harnais", "modele", "1. contexte", exit=(0.3, 0), entry=(0.3, 1), offset=(-52, 0))
d.edge("e2", "modele", "harnais", "2. tool call", exit=(0.7, 1), entry=(0.7, 0), offset=(66, 0))
d.edge("e3", "harnais", "controle", "3. vérifie", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e4a", "controle", "outils", "4. exécute", exit=(1, 0.5), entry=(0, 0.5), points=[(820, 285), (820, 220)], at=-0.52, offset=(46, 0))
d.edge("e4b", "controle", "mcp", None, exit=(1, 0.5), entry=(0, 0.5), points=[(820, 285), (820, 350)])
d.edge("e5a", "outils", "contexte", None, exit=(1, 0.5), entry=(1, 0.55), points=[(1020, 220), (1020, 444)])
d.edge("e5b", "mcp", "contexte", "5. résultat", exit=(0.5, 1), entry=(1, 0.55), points=[(925, 444)], at=0.3)
d.edge("e6", "contexte", "harnais", "6. on recommence", exit=(0, 0.55), entry=(0.5, 1), points=[(430, 444)], at=-0.2)

d.text("note", 40, 540, 1000, 40,
       "Le modèle demande, le harness exécute. La boucle s'arrête quand le modèle répond sans tool call.",
       size=14, italic=True, color="#475569")

