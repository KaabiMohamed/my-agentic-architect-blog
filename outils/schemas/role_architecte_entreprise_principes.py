from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Le cycle principes, standards, plateformes", 1080, 560, name="Cycle des principes")

d.text("sous-titre", 32, 62, 1020, 24,
       "Un standard n'est appliqué que s'il devient le chemin le plus court ; le terrain fait réviser les principes.",
       size=14, color="#475569")

W, H = 260, 100
X = [40, 400, 760]
Y1, Y2 = 140, 340

d.box("princ", X[0], Y1, W, H, "Principes d'entreprise", kind="agent", size=15,
      sub="énoncé, justification,\nimplications")
d.box("std", X[1], Y1, W, H, "Standards", kind="agent", size=15,
      sub="catalogue, cycle de vie :\nadopter, contenir, retirer")
d.box("plat", X[2], Y1, W, H, "Capacités de plateforme", kind="outil", size=15,
      sub="golden paths,\npolicy-as-code dans le CI/CD")

d.box("app", X[2], Y2, W, H, "Architectes produit", kind="humain", size=15,
      sub="appliquent dans leur ART,\ndemandent des dérogations")
d.box("remonte", X[1], Y2, W, H, "Remontées du terrain", kind="note", size=15,
      sub="irritants, dérogations,\ntrajectoires du patrimoine")
d.box("conso", X[0], Y2, W, H, "Consolidation", kind="agent", size=15,
      sub="registre des dérogations,\nrevue de portefeuille")

d.edge("e1", "princ", "std", label="déclinés en", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "std", "plat", label="deviennent", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e3", "plat", "app", label="outillent", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e4", "app", "remonte", label="signalent", exit=(0, 0.5), entry=(1, 0.5))
d.edge("e5", "remonte", "conso", label="alimentent", exit=(0, 0.5), entry=(1, 0.5))
d.edge("e6", "conso", "princ", label="fait réviser", exit=(0.5, 0), entry=(0.5, 1), dashed=True)

ids = ["princ", "std", "plat", "app", "remonte", "conso"]
for i, id_ in enumerate(ids):
    b = d.boxes[id_]
    d.badge(f"b{i}", b.x, b.y, i + 1)

d.text("note", 32, 490, 1020, 44,
       "En violet, ce que tient l'architecte d'entreprise ; la plateforme et les trains font le reste.",
       size=14, italic=True, color="#475569")
