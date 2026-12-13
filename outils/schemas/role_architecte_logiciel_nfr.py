from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Une NFR qui devient exécutable", 1320, 540, name="Architecte logiciel : une NFR exécutable")

d.text("sous-titre", 32, 62, 1240, 24,
       "D'un attribut de qualité à un contrôle du pipeline, puis la boucle quand le contrôle échoue.",
       size=14, color="#475569")

W, H, GAP, X0 = 250, 100, 80, 40
xs = [X0 + i * (W + GAP) for i in range(4)]
Y1, Y2 = 120, 320

d.box("s1", xs[0], Y1, W, H, "Attribut de qualité", kind="service", sub="performance, sécurité,\nmodifiabilité…")
d.box("s2", xs[1], Y1, W, H, "Scénario", kind="agent", sub="source, stimulus,\nréponse, mesure")
d.box("s3", xs[2], Y1, W, H, "Seuil", kind="agent", sub="un chiffre vérifiable :\np95, couplage, CVE")
d.box("s4", xs[3], Y1, W, H, "Fitness function en CI", kind="outil", sub="contrôle à chaque build")
d.box("s5", xs[3], Y2, W, H, "Alerte ou blocage", kind="risque", sub="le build échoue\nou le tableau de bord alerte")
d.box("s6", xs[2], Y2, W, H, "Correction du code", kind="humain", sub="l'équipe corrige la dérive")
d.box("s7", xs[1], Y2, W, H, "Révision de la NFR", kind="note", sub="avec l'architecte solution\nsi la NFR est celle du produit")

for i, (a, b, v) in enumerate([("s1", "s2", "précise"), ("s2", "s3", "chiffre"), ("s3", "s4", "automatise")]):
    d.edge(f"h{i}", a, b, label=v, exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16))
d.edge("e45", "s4", "s5", label="détecte un écart", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e56", "s5", "s6", label="bloque", exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16))
d.edge("e64", "s6", "s4", label="relance", exit=(0.85, 0), entry=(0.15, 1), dashed=True)
d.edge("e57", "s5", "s7", label="remet en cause le seuil", exit=(0.5, 1), entry=(0.5, 1),
       points=[(1155, 465), (495, 465)], dashed=True)
d.edge("e72", "s7", "s2", label="réécrit le scénario", exit=(0.5, 0), entry=(0.5, 1), dashed=True)

for n in range(1, 8):
    b = d.boxes[f"s{n}"]
    d.badge(f"n{n}", b.x + 18, b.y + 18, n)

d.text("note", 32, 492, 1240, 24,
       "« Être maintenable » ne se teste pas ; « complexité cyclomatique inférieure à cinq » se teste.",
       size=14, italic=True, color="#475569")
