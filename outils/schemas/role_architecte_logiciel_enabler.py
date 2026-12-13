from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("D'un enabler à la production", 1320, 470, name="Architecte logiciel : d'un enabler à la production")

d.text("sous-titre", 32, 62, 1240, 24,
       "Le parcours d'un enabler d'architecture dans un PI, vu par l'architecte logiciel. Les numéros renvoient aux étapes du texte.",
       size=14, color="#475569")

W, H, GAP, X0 = 250, 100, 80, 40
xs = [X0 + i * (W + GAP) for i in range(4)]
Y1, Y2 = 120, 300

haut = [
    ("s1", "Enabler reçu", "de l'architecte solution\ndu produit, avec ses NFR", "service"),
    ("s2", "Atelier de conception", "avec l'équipe agile :\noptions et trade-offs", "agent"),
    ("s3", "Découpage en stories", "enabler stories tenables\ndans une itération", "agent"),
    ("s4", "ADR si structurant", "contexte, options,\ndécision, conséquences", "note"),
]
bas = [  # de droite à gauche
    ("s5", "Développement", "l'équipe construit,\nl'architecte revoit", "humain"),
    ("s6", "Fitness function", "ajoutée au pipeline :\nla décision devient un contrôle", "outil"),
    ("s7", "System Demo", "ce que l'enabler\nrend possible", "service"),
    ("s8", "Runway disponible", "les prochaines features\nsans refonte", "outil"),
]
for i, (k, lab, sub, kind) in enumerate(haut):
    d.box(k, xs[i], Y1, W, H, lab, kind=kind, sub=sub)
for i, (k, lab, sub, kind) in enumerate(bas):
    d.box(k, xs[3 - i], Y2, W, H, lab, kind=kind, sub=sub)

verbes_haut = ["partage", "découpe", "consigne"]
for i in range(3):
    d.edge(f"h{i}", haut[i][0], haut[i + 1][0], label=verbes_haut[i],
           exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16))
d.edge("v", "s4", "s5", label="guide", exit=(0.5, 1), entry=(0.5, 0))
verbes_bas = ["outille", "prouve", "étend"]
for i in range(3):
    d.edge(f"b{i}", bas[i][0], bas[i + 1][0], label=verbes_bas[i],
           exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16))

for n, (k, *_r) in enumerate(haut + bas, start=1):
    b = d.boxes[k]
    d.badge(f"n{n}", b.x + 18, b.y + 18, n)

d.text("note", 32, 428, 1240, 24,
       "Étape 4 : une décision interne au système devient un ADR de système ; une décision qui engage d'autres équipes remonte à l'architecte solution.",
       size=14, italic=True, color="#475569")
