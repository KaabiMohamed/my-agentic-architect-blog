from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Le pipeline d'évaluation : du dataset à la porte de release", 1160, 620, name="Pipeline d'évaluation")

d.frame("ci", 30, 80, 1100, 250, "Offline · CI, à chaque changement de modèle, prompt ou outil", kind="systeme")

W, H, Y = 160, 96, 165
steps = [
    ("ds", "Golden dataset", "cas versionnés\nattendus · tags", "donnees", "cylinder"),
    ("sut", "Système testé", "vrai modèle\noutils en sandbox", "agent", "rounded"),
    ("as", "Assertions", "schéma · outils\nappelés · invariants", "outil", "rounded"),
    ("judge", "LLM-as-judge", "rubrique\npar paires · notes", "agent", "rounded"),
    ("rep", "Rapport", "scores · coût\nversions · diff", "service", "rect"),
    ("gate", "Porte de\nrelease", None, "accent", "rounded"),
]
for i, (id, label, sub, kind, shape) in enumerate(steps):
    d.box(id, 50 + i * 182, Y, W, H, label, kind=kind, sub=sub, shape=shape, size=14)
for a, b in zip(steps, steps[1:]):
    d.edge(f"e-{a[0]}", a[0], b[0], exit=(1, 0.5), entry=(0, 0.5))

d.text("t-as", 414, 272, 160, 40, "échec = stop,\npas besoin de juge", size=12, italic=True, color="#475569", align="center")
d.text("t-j", 592, 272, 160, 40, "seulement ce que\nle code ne juge pas", size=12, italic=True, color="#475569", align="center")

# Sorties de la porte
d.box("ok", 860, 375, 120, 50, "Release", kind="outil", size=14)
d.box("ko", 1000, 375, 120, 50, "Bloquée", kind="risque", size=14)
d.edge("g-ok", "gate", "ok", "seuils tenus", exit=(0.3, 1), entry=(0.5, 0), points=[(988, 352), (920, 352)], at=0.45, offset=(0, 0), size=12)
d.edge("g-ko", "gate", "ko", exit=(0.7, 1), entry=(0.5, 0), points=[(1036, 352), (1060, 352)], color="#dc2626")

# Entrées et boucles
d.frame("ext", 30, 440, 800, 150, "Online · production", kind="zone")
d.box("prod", 50, 480, 200, 60, "Traces de production", kind="service", sub="échantillon · incidents", size=14)
d.box("hum", 410, 480, 200, 60, "Annotations humaines", kind="humain", sub="experts métier", size=14)
d.edge("prod-ds", "prod", "ds", "nouveaux cas", exit=(0.5, 0), entry=(0.5, 1), dashed=True, at=-0.2)
d.edge("hum-j", "hum", "judge", "calibration", exit=(0.88, 0), entry=(0.9, 1), points=[(586, 405), (740, 405)], dashed=True, color="#db2777", at=-0.5)
d.edge("prod-hum", "prod", "hum", "à relire", exit=(1, 0.5), entry=(0, 0.5), dashed=True, offset=(0, -12), size=12)
d.box("online", 640, 480, 170, 60, "Juge en ligne", kind="agent", sub="mêmes rubriques", size=14)
d.edge("on-prod", "online", "prod", "notes en ligne", exit=(0.5, 1), entry=(0.5, 1), points=[(725, 565), (150, 565)], dashed=True, color="#94a3b8", size=12)
