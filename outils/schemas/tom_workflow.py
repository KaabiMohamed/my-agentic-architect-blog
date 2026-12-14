"""Concevoir un target operating model : workflow en huit étapes (schéma conceptuel)."""
from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Concevoir un target operating model : de l'ambition à la trajectoire", 1240, 560,
            name="TOM, workflow de conception")
d.text("sous-titre", 32, 62, 1180, 24,
       "En haut, on décide où aller ; en bas, comment y aller et comment savoir qu'on y arrive.",
       size=14, color="#475569")

W, H, GAP = 230, 100, 80
X = [40 + i * (W + GAP) for i in range(4)]
Y1, Y2 = 130, 340

haut = [
    ("ambition", "Ambition stratégique", "ce que l'entreprise\nveut mieux faire", "humain"),
    ("asis", "Diagnostic as-is", "capacités, irritants,\ncoûts, maturité", "service"),
    ("principes", "Principes de conception", "les choix qui guideront\ntoutes les options", "agent"),
    ("options", "Options de TOM", "deux ou trois modèles\ncomparés et chiffrés", "agent"),
]
bas = [  # de droite à gauche
    ("tom", "TOM retenu", "six dimensions POLISM,\nchiffré et daté", "agent", 3),
    ("ecarts", "Analyse d'écarts", "ce qui change,\npour qui, à quel coût", "service", 2),
    ("vagues", "Trajectoire en vagues", "paliers stables,\nquick wins d'abord", "outil", 1),
    ("mesure", "Pilotage et mesure", "indicateurs de résultat,\nrevue annuelle", "outil", 0),
]
for i, (id_, lab, sub, kind) in enumerate(haut):
    d.box(id_, X[i], Y1, W, H, lab, kind=kind, sub=sub, size=15)
    d.badge(f"b{i + 1}", X[i] + 4, Y1 + 4, i + 1)
for j, (id_, lab, sub, kind, col) in enumerate(bas):
    d.box(id_, X[col], Y2, W, H, lab, kind=kind, sub=sub, size=15)
    d.badge(f"b{j + 5}", X[col] + 4, Y2 + 4, j + 5)

for i, v in enumerate(["éclaire", "fonde", "cadrent"]):
    d.edge(f"h{i}", haut[i][0], haut[i + 1][0], label=v, exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16), size=12)
d.edge("options-tom", "options", "tom", label="arbitrage", exit=(0.5, 1), entry=(0.5, 0), size=12)
for a, b, v in [("tom", "ecarts", "compare"), ("ecarts", "vagues", "découpe"), ("vagues", "mesure", "livre")]:
    d.edge(f"{a}-{b}", a, b, label=v, exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16), size=12)
d.edge("boucle", "mesure", "ambition", label="révise", exit=(0.5, 0), entry=(0.5, 1), dashed=True, size=12)

d.text("note", 40, 480, 1160, 44,
       "Le TOM n'est pas un organigramme : c'est la description, sur six dimensions, de la façon dont l'entreprise délivrera sa valeur. Sans trajectoire ni mesure, il reste une intention.",
       size=14, italic=True, color="#475569")
