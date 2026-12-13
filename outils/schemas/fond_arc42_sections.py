from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("arc42 · les douze sections en trois familles", 1160, 500, name="arc42 sections")

familles = [
    ("ex", "Exigences et cadre", "zone", ["1 · Introduction et objectifs", "2 · Contraintes", "3 · Contexte et périmètre"]),
    ("st", "Solution et structures", "systeme", ["4 · Stratégie de solution", "5 · Vue en blocs", "6 · Vue d'exécution",
                                               "7 · Vue de déploiement", "8 · Concepts transverses"]),
    ("de", "Décisions, qualité, risques", "zone", ["9 · Décisions d'architecture", "10 · Exigences de qualité",
                                                  "11 · Risques et dette technique", "12 · Glossaire"]),
]
X0, FW, GAP = 40, 320, 60
for i, (fid, titre, kind, sections) in enumerate(familles):
    x = X0 + i * (FW + GAP)
    d.frame(fid, x, 80, FW, 380, titre, kind=kind)
    for j, s in enumerate(sections):
        d.box(f"{fid}{j}", x + 20, 125 + j * 64, FW - 40, 50, s, kind="service", shape="rect", size=14)
    if i < 2:
        d.edge(f"f{i}", None, None, p0=(x + FW + 6, 270), p1=(x + FW + GAP - 6, 270), width=2.2)

d.text("note", 40, 470, 1080, 24,
       "Du plus général au plus détaillé ; on ne remplit que les sections utiles au projet.",
       size=14, italic=True, color="#475569")
