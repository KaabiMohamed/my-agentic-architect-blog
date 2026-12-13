from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Où vit le plan ?", 1080, 520, name="Graph ou agent ouvert")

# --- Graphe : le plan est dans le code ---------------------------------------
d.frame("g", 40, 80, 480, 410, "Graph : le plan est dans le code", kind="zone")
d.box("g-in", 205, 125, 150, 44, "Inbox", kind="externe", size=14)
d.box("g-classer", 205, 200, 150, 50, "Classer", kind="accent")
d.box("g-tache", 95, 290, 150, 50, "Proposer une tâche", kind="service", size=14)
d.box("g-note", 315, 290, 150, 50, "Proposer une note", kind="service", size=14)
d.box("g-valide", 205, 375, 150, 50, "L'utilisateur valide", kind="humain", size=14)
d.edge("g1", "g-in", "g-classer", exit=(0.5, 1), entry=(0.5, 0))
d.edge("g2", "g-classer", "g-tache", "tâche", exit=(0.25, 1), entry=(0.5, 0), points=[(242.5, 270), (170, 270)], at=0.1, offset=(0, -1))
d.edge("g3", "g-classer", "g-note", "note", exit=(0.75, 1), entry=(0.5, 0), points=[(317.5, 270), (390, 270)], at=0.1, offset=(0, -1))
d.edge("g4", "g-tache", "g-valide", exit=(0.5, 1), entry=(0.25, 0), points=[(170, 358), (242.5, 358)])
d.edge("g5", "g-note", "g-valide", exit=(0.5, 1), entry=(0.75, 0), points=[(390, 358), (317.5, 358)])
d.text("g-legende", 60, 440, 440, 40,
       "Le modèle ne choisit qu'aux embranchements prévus.\nChemins finis : on teste chaque chemin.",
       size=13, color="#475569", align="center")

# --- Agent ouvert : le plan est dans le modèle ---------------------------------
d.frame("a", 560, 80, 480, 410, "Agent ouvert : le plan est dans le modèle", kind="zone")
d.frame("a-garde", 585, 125, 430, 300, "Guardrails : permissions, hooks", kind="frontiere")
d.box("a-modele", 735, 248, 130, 56, "Modèle", kind="accent")
d.box("a-t1", 610, 165, 140, 46, "Lire un fichier", kind="outil", size=14)
d.box("a-t2", 835, 165, 160, 46, "Lancer une commande", kind="outil", size=14)
d.box("a-t3", 610, 345, 140, 46, "Appeler une API", kind="outil", size=14)
d.box("a-t4", 850, 345, 140, 46, "Serveur MCP", kind="outil", size=14)
for i, t in enumerate(["a-t1", "a-t2", "a-t3", "a-t4"], 1):
    d.edge(f"a{i}", "a-modele", t, start_arrow="block")
d.text("a-legende", 580, 440, 440, 40,
       "Le modèle choisit l'outil et les arguments à chaque tour.\nChemins non bornés : on teste par scénarios et évals.",
       size=13, color="#475569", align="center")
