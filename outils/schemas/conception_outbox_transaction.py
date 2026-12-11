from schemas import Diagram

d = Diagram("Une transaction : l'état et ses événements, ensemble ou pas du tout", 1160, 730, name="Transaction outbox")

X = {"n": 140, "a": 420, "r": 700, "pg": 990}
d.box("n", 40, 80, 200, 60, "Nœud du graphe", kind="agent", sub="un tour")
d.box("a", 320, 80, 200, 60, "Agrégat", kind="outil", sub="PreConsultation, version 4")
d.box("r", 600, 80, 200, 60, "Dépôt", kind="service", sub="port piloté")
d.box("pg", 890, 72, 200, 76, "PostgreSQL", kind="donnees", shape="cylinder", sub="état + outbox")

for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 148 if k == "pg" else 140), p1=(cx, 660), arrow="none", dashed=True,
           color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "n", "a", 190, "1 · appliquer_tour")
d.box("n2", 300, 210, 240, 56, "2 · enregistre step.completed", kind="note", size=13,
      sub="clé = nom de l'étape")
msg("m3", "n", "r", 300, "3 · sauvegarder l'agrégat")
msg("m4", "r", "a", 340, "4 · récupère les événements enregistrés", dashed=True)

d.frame("tx", 560, 370, 580, 280, "Une seule transaction", kind="systeme")
msg("m5", "r", "pg", 430, "5 · état, si version = 4 → version 5")
d.box("n5", 575, 446, 250, 56, "0 ligne : conflit de version", kind="risque", size=13,
      sub="annulation : ni état, ni événement")
msg("m6", "r", "pg", 530, "6 · événements dans l'outbox")
d.box("n6", 860, 546, 265, 46, "event_id déjà présent : ignoré", kind="note", size=13)
msg("m7", "pg", "r", 625, "7 · commit", dashed=True)

d.text("note", 30, 678, 1100, 40,
       "event_id = <type>:<pre_consultation_id>:<key>. Un nœud rejoué après une reprise réécrit le même identifiant : l'outbox le dédoublonne à l'émission.",
       size=14, italic=True, color="#475569")
