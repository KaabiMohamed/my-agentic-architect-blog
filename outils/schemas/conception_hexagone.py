from schemas import Diagram

d = Diagram("L'hexagone de l'assistant : ports, adaptateurs, sens des dépendances", 1200, 660, name="Hexagone")

d.text("sous-titre", 32, 62, 1140, 24,
       "À gauche, ce qui appelle l'application ; à droite, ce qu'elle appelle. Les dépendances du code pointent toujours vers l'intérieur.",
       size=14, color="#475569")

# Côté pilotant
d.text("t-pilotant", 30, 108, 220, 20, "CÔTÉ PILOTANT", size=13, bold=True, color="#475569")
d.box("api", 30, 140, 200, 64, "API", kind="service", size=15, sub="front patient, console")
d.box("cli", 30, 240, 200, 64, "CLI locale", kind="service", size=15, sub="converser en développement")
d.box("tests", 30, 340, 200, 64, "Tests, evals", kind="service", size=15, sub="leur propre racine")

# Application
d.frame("app", 290, 100, 610, 470, "Application", kind="systeme")
d.box("tour", 320, 240, 160, 64, "Traiter un tour", kind="accent", size=14, sub=None)
d.box("graphe", 520, 145, 180, 70, "Graphe du tour", kind="agent", size=15, sub="orchestration")
d.frame("dom", 510, 255, 200, 230, "Domaine", kind="zone")
d.box("agg", 525, 295, 170, 56, "PreConsultation", kind="outil", size=14, sub="agrégat")
d.box("val", 525, 365, 170, 56, "Validation des slots", kind="outil", size=13, sub="service de domaine")
d.text("pur", 525, 432, 170, 40, "ne dépend de rien", size=13, italic=True, color="#475569", align="center")

ports = [
    ("p1", 145, "Guards", "entrée, réponse"),
    ("p2", 235, "Modèle", "slots, réponse, synthèse"),
    ("p3", 325, "Dépôt", "agrégat + outbox"),
    ("p4", 415, "Horloge", "instant courant"),
]
for id, y, label, sub in ports:
    d.box(id, 740, y, 140, 60, label, kind="accent", size=14)
    d.text(id + "-s", 740, y + 62, 140, 18, sub, size=12, color="#475569", align="center")

# Appels côté pilotant
for src, ey in (("api", 0.2), ("cli", 0.5), ("tests", 0.8)):
    d.edge("c-" + src, src, "tour", exit=(1, 0.5), entry=(0, ey))
d.edge("c-tour", "tour", "graphe", exit=(1, 0.3), entry=(0, 0.5), points=[(500, 259), (500, 180)])
d.edge("c-dom", "graphe", "agg", exit=(0.5, 1), entry=(0.5, 0))
for id, y, *_ in ports:
    d.edge("c-" + id, "graphe", id, exit=(1, 0.5), entry=(0, 0.5), points=[(720, 180), (720, y + 30)],
           color="#94a3b8", width=1.3)

# Côté piloté
d.text("t-pilote", 960, 108, 220, 20, "CÔTÉ PILOTÉ", size=13, bold=True, color="#475569")
d.box("gw", 960, 160, 210, 90, "Model gateway", kind="outil", size=15, sub="un adaptateur par rôle,\nvers les fournisseurs")
d.box("pg", 960, 325, 210, 60, "PostgreSQL", kind="donnees", shape="cylinder", size=15)
d.box("clk", 960, 415, 210, 60, "Horloge système", kind="service", size=14)

d.edge("i1", "gw", "p1", exit=(0, 0.25), entry=(1, 0.5), dashed=True, color="#4f46e5")
d.edge("i2", "gw", "p2", exit=(0, 0.75), entry=(1, 0.5), dashed=True, color="#4f46e5")
d.edge("i3", "pg", "p3", exit=(0, 0.55), entry=(1, 0.5), dashed=True, color="#4f46e5")
d.edge("i4", "clk", "p4", exit=(0, 0.5), entry=(1, 0.5), dashed=True, color="#4f46e5")

d.box("faux", 960, 500, 210, 66, "En test : un faux par port", kind="note", size=13,
      sub="faux scriptés, dépôt en mémoire,\nhorloge fixe")

# Légende
d.edge("lg1", None, None, p0=(30, 610), p1=(80, 610))
d.text("lg1t", 90, 601, 300, 20, "appel à l'exécution", size=13, color="#475569")
d.edge("lg2", None, None, p0=(260, 610), p1=(310, 610), dashed=True, color="#4f46e5")
d.text("lg2t", 320, 601, 520, 20, "dépendance du code : l'adaptateur implémente le port, vers l'intérieur",
       size=13, color="#475569")
d.box("lg3", 860, 598, 60, 26, "port", kind="accent", size=12)
d.text("lg3t", 930, 601, 260, 20, "posé par l'application, dans ses termes", size=13, color="#475569")
