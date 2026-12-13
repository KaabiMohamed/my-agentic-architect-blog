import math
from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("TOGAF · le cycle ADM", 1120, 870, name="TOGAF ADM")

CX, CY, RX, RY = 560, 495, 380, 280
W, H = 215, 70
phases = [
    ("A", "A · Vision", None),
    ("B", "B · Architecture\nmétier", None),
    ("C", "C · Architecture des SI", "données + applications"),
    ("D", "D · Architecture\ntechnique", None),
    ("E", "E · Opportunités\net solutions", None),
    ("F", "F · Planification\nde la migration", None),
    ("G", "G · Gouvernance de la\nmise en œuvre", None),
    ("H", "H · Gestion du\nchangement", None),
]
for i, (id, label, sub) in enumerate(phases):
    ang = math.radians(-90 + 45 * i)
    x, y = CX + RX * math.cos(ang), CY + RY * math.sin(ang)
    d.box(id, round(x - W / 2), round(y - H / 2), W, H, label, kind="agent" if id == "A" else "service", size=14, sub=sub)

d.box("P", CX - 150, 76, 300, 64, "Préliminaire", kind="externe", size=15, sub="préparer la capacité d'architecture")
d.box("R", CX - 95, CY - 48, 190, 96, "Gestion des\nexigences", kind="note", shape="ellipse", size=15)

d.edge("pa", "P", "A", exit=(0.5, 1), entry=(0.5, 0))
ids = [p[0] for p in phases]
for a, b in zip(ids, ids[1:] + ids[:1]):
    d.edge(f"{a}{b}", a, b, width=2)
for id in ids:
    d.edge(f"r{id}", "R", id, arrow="none", dashed=True, color="#94a3b8", width=1.2)

d.text("note", 40, 832, 1040, 24,
       "Un cycle itératif : la phase H peut relancer un passage complet ou partiel ; les exigences irriguent toutes les phases.",
       size=14, italic=True, color="#475569")
