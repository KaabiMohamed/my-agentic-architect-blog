from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("La dette technique, du constat à la capacité", 1200, 470, name="Architecte logiciel : gestion de la dette")

d.text("sous-titre", 32, 62, 1140, 24,
       "Rendre la dette négociable : la chiffrer, la proposer comme enabler, la défendre avant le PI Planning.",
       size=14, color="#475569")

W, H, GAP, X0 = 300, 100, 110, 40
xs = [X0 + i * (W + GAP) for i in range(3)]
Y1, Y2 = 120, 300

d.box("s1", xs[0], Y1, W, H, "Dette repérée", kind="risque", sub="revues, incidents,\nPoC passé en production")
d.box("s2", xs[1], Y1, W, H, "Dette chiffrée", kind="note", sub="registre, coût de portage estimé")
d.box("s3", xs[2], Y1, W, H, "Proposée comme enabler", kind="agent", sub="bénéfice attendu : délai,\nincidents, coût")
d.box("s4", xs[2], Y2, W, H, "Arbitrée avec le PM", kind="service", sub="capacity allocation,\navant le PI Planning")
d.box("s5", xs[1], Y2, W, H, "Traitée", kind="humain", sub="enabler stories\npendant les itérations")
d.box("s6", xs[0], Y2, W, H, "Mesurée", kind="outil", sub="montrée en System Demo,\ncoût de portage revu")

for i, (a, b, v) in enumerate([("s1", "s2", "consigne"), ("s2", "s3", "traduit")]):
    d.edge(f"h{i}", a, b, label=v, exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16))
d.edge("v", "s3", "s4", label="défend", exit=(0.5, 1), entry=(0.5, 0))
for i, (a, b, v) in enumerate([("s4", "s5", "planifie"), ("s5", "s6", "vérifie")]):
    d.edge(f"b{i}", a, b, label=v, exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16))
d.edge("boucle", "s6", "s1", label="met à jour le registre", exit=(0.5, 0), entry=(0.5, 1), dashed=True)

for n in range(1, 7):
    b = d.boxes[f"s{n}"]
    d.badge(f"n{n}", b.x + 18, b.y + 18, n)

d.text("note", 32, 428, 1140, 24,
       "SAFe ne fixe aucun pourcentage de capacité pour la dette : la part se négocie à partir des coûts mesurés.",
       size=14, italic=True, color="#475569")
