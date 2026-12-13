from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("TOGAF · l'Enterprise Continuum", 1120, 330, name="Enterprise Continuum")

etapes = [("f", "Fondation", "générique à tout SI"), ("s", "Systèmes communs", "ex. sécurité, réseau"),
          ("i", "Industrie", "ex. normes du voyage"), ("o", "Organisation", "propre à l'entreprise")]
for i, (id, label, sub) in enumerate(etapes):
    d.box(id, 40 + i * 270, 110, 220, 90, label, kind="agent" if id == "o" else "service", size=16, sub=sub)
for a, b in zip("fsi", "sio"):
    d.edge(f"{a}{b}", a, b, exit=(1, 0.5), entry=(0, 0.5), width=2)

d.edge("axe", None, None, p0=(40, 240), p1=(1070, 240), color="#94a3b8", width=1.2)
d.text("gen", 40, 250, 300, 20, "plus générique, plus réutilisable", size=13, color="#475569")
d.text("spe", 770, 250, 300, 20, "plus spécifique à l'entreprise", size=13, color="#475569", align="right")

d.text("note", 40, 290, 1040, 24,
       "Avant d'inventer, on réutilise ce qui existe plus à gauche.",
       size=14, italic=True, color="#475569")
