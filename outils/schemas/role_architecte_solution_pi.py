from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Un PI vu par l'architecte du produit", 1180, 560, name="Architecte solution sur un PI")

d.text("sous-titre", 32, 62, 1120, 24,
       "Cycle de 8 à 12 semaines. En haut, les événements SAFe ; en bas, le suivi continu que SAFe ne prescrit pas.",
       size=14, color="#475569")

etapes = [
    ("pre", "Pré-PI", "enablers cadrés,\nrunway, NFR,\ncapacité avec le PM"),
    ("j1", "PI Planning, jour 1", "vision d'architecture,\nenablers, NFR du PI"),
    ("j2", "PI Planning, revue", "plans, dépendances,\nrisques"),
    ("it", "Itérations", "ART Sync, revues\nde conception,\narbitrages"),
    ("demo", "System Demo", "fondations\ntechniques montrées"),
    ("ia", "Inspect & Adapt", "bilan, problèmes,\nprochains enablers"),
]
x, w, gap = 30, 174, 14
for i, (id_, lab, sub) in enumerate(etapes):
    d.box(id_, x + i * (w + gap), 120, w, 110, lab, kind="agent" if i in (0, 1) else "service",
          size=15, sub=sub)
    d.badge(f"b{i + 1}", x + i * (w + gap) + 4, 124, i + 1)
    if i:
        prev = etapes[i - 1][0]
        d.edge(f"e{i}", prev, id_, exit=(1, 0.5), entry=(0, 0.5))

d.edge("boucle", "ia", "pre", label="PI suivant", exit=(0.5, 1), entry=(0.5, 1),
       points=[(1063, 268), (117, 268)], dashed=True, at=0.0)

d.frame("continu", 30, 310, 1118, 150, "En continu, hors SAFe : pratique de terrain", kind="groupe")
suivi = [
    ("traj", "Trajectoire du patrimoine", "modernisation, irritants"),
    ("fin", "FinOps", "coût du run, coût unitaire"),
    ("res", "Résilience", "incidents, reprise, NFR tenues"),
    ("obs", "Obsolescence", "fins de support, versions"),
]
w2, gap2 = 258, 20
for i, (id_, lab, sub) in enumerate(suivi):
    d.box(id_, 50 + i * (w2 + gap2), 352, w2, 80, lab, kind="note", size=15, sub=sub)


d.text("note", 30, 488, 1118, 44,
       "Ce qui sort du suivi continu devient des enablers proposés au Product Manager pour le PI suivant.",
       size=14, italic=True, color="#475569")
