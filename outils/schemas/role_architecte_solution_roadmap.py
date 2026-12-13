from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("De la roadmap au run : le workflow de l'architecte du produit", 1360, 560,
            name="Architecte solution, de la roadmap au run")

d.text("sous-titre", 32, 62, 1300, 24,
       "Un besoin devient un enabler, passe par le PI, part en production, puis le suivi du run fait naître l'enabler suivant.",
       size=14, color="#475569")

W, H, GAP = 200, 96, 70
X = [40 + i * (W + GAP) for i in range(5)]
Y1, Y2 = 130, 330

haut = [
    ("besoin", "Besoin métier", "objectif, irritant,\nroadmap annuelle", "humain"),
    ("cadrage", "Cadrage avec le PM", "ce que ça débloque,\noptions chiffrées", "agent"),
    ("enabler", "Enabler cadré", "estimé, WSJF,\npart de capacité", "agent"),
    ("pip", "PI Planning", "vision d'architecture,\nrevue des plans", "service"),
    ("iter", "Itérations", "revues de conception,\nADR, arbitrages", "service"),
]
for i, (id_, lab, sub, kind) in enumerate(haut):
    d.box(id_, X[i], Y1, W, H, lab, kind=kind, sub=sub, size=15)
    d.badge(f"b{i + 1}", X[i] + 4, Y1 + 4, i + 1)

bas = [  # de droite à gauche
    ("demo", "System Demo", "fondations\ntechniques montrées", "service", 4),
    ("prod", "Mise en production", "Release on Demand,\néquipes et run", "outil", 3),
    ("run", "Suivi du run", "FinOps, résilience,\nobsolescence", "agent", 2),
    ("nouvel", "Nouvel enabler", "trajectoire\ndu patrimoine", "agent", 1),
]
d.frame("hors", 290, 288, 510, 158, "Hors SAFe", kind="groupe")
for j, (id_, lab, sub, kind, col) in enumerate(bas):
    d.box(id_, X[col], Y2, W, H, lab, kind=kind, sub=sub, size=15)
    d.badge(f"b{j + 6}", X[col] + 4, Y2 + 4, j + 6)

verbes = ["déclenche", "formalise", "entre au", "planifie"]
for i, v in enumerate(verbes):
    d.edge(f"h{i}", haut[i][0], haut[i + 1][0], label=v, exit=(1, 0.5), entry=(0, 0.5),
           offset=(0, -16), size=12)
d.edge("iter-demo", "iter", "demo", label="intègre", exit=(0.5, 1), entry=(0.5, 0), size=12)
for a, b, v in [("demo", "prod", "livre"), ("prod", "run", "alimente"), ("run", "nouvel", "révèle")]:
    d.edge(f"{a}-{b}", a, b, label=v, exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16), size=12)
d.edge("boucle", "nouvel", "cadrage", label="repart au", exit=(0.7, 0), entry=(0.7, 1), size=12)

d.text("legende", 40, 336, 220, 100,
       "Rose : métier\nIndigo : architecte (avec le PM)\nGris : événements SAFe\nVert : équipes et run",
       size=13, color="#475569")

d.text("note", 40, 480, 1280, 44,
       "Le PM priorise ; l'architecte cadre, revoit et mesure. Un indicateur du run qui ne produit jamais d'enabler est à supprimer.",
       size=14, italic=True, color="#475569")
