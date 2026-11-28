from schemas import Diagram

d = Diagram("A2A entre agents, MCP entre un agent et ses outils", 1080, 500, name="A2A et MCP")

# Organisation A : l'assistant qui délègue
d.frame("orgA", 40, 80, 400, 340, "Organisation A", kind="zone")
d.box("assistant", 140, 120, 200, 64, "Assistant", kind="agent", sub="client A2A")
d.box("agenda", 70, 320, 160, 50, "Agenda", kind="outil", size=14)
d.box("politique", 250, 320, 160, 50, "Politique voyage", kind="outil", size=14)
d.edge("a1", "assistant", "agenda", "MCP", exit=(0.5, 1), entry=(0.5, 0), points=[(240, 260), (150, 260)], at=-0.55, offset=(0, 0))
d.edge("a2", "assistant", "politique", None, exit=(0.5, 1), entry=(0.5, 0), points=[(240, 260), (330, 260)])

# Organisation B : l'agent distant, opaque
d.frame("orgB", 620, 80, 420, 340, "Organisation B : opaque", kind="systeme")
d.box("distant", 740, 120, 200, 64, "Agent distant", kind="agent", sub="serveur A2A")
d.box("dispo", 650, 320, 120, 50, "Disponibilités", kind="outil", size=14)
d.box("tarifs", 785, 320, 110, 50, "Tarifs", kind="outil", size=14)
d.box("billet", 905, 320, 120, 50, "Billetterie", kind="outil", size=14)
d.edge("b1", "distant", "dispo", "MCP ou REST", exit=(0.5, 1), entry=(0.5, 0), points=[(840, 260), (710, 260)], at=-0.62, offset=(-56, 0))
d.edge("b2", "distant", "tarifs", None, exit=(0.5, 1), entry=(0.5, 0))
d.edge("b3", "distant", "billet", None, exit=(0.5, 1), entry=(0.5, 0), points=[(840, 260), (965, 260)])

# A2A entre les deux
d.edge("m1", "assistant", "distant", "A2A : confie une mission", exit=(1, 0.35), entry=(0, 0.35), offset=(0, -16))
d.edge("m2", "distant", "assistant", "états de tâche, résultat", exit=(0, 0.7), entry=(1, 0.7), dashed=True, offset=(0, 16))

d.text("note", 40, 445, 1000, 30,
       "MCP délègue une fonction typée ; A2A délègue une mission à un agent qui raisonne, sans montrer ses outils.",
       size=14, italic=True, color="#475569")
