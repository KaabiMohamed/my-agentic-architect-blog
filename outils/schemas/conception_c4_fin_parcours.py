from schemas import Diagram

d = Diagram("Vue dynamique : la fin du parcours", 1200, 710, name="Fin de parcours")

cols = [
    ("pat", "Patient", "humain", None),
    ("med", "Médecin", "humain", None),
    ("con", "Console\nmédecin", "service", None),
    ("api", "API", "service", None),
    ("run", "Runtime\nd'agents", "agent", None),
    ("pg", "PostgreSQL", "donnees", None),
    ("rel", "Relais\nd'outbox", "service", None),
    ("gw", "Model\ngateway", "outil", None),
]
X = {}
for i, (id, label, kind, sub) in enumerate(cols):
    cx = 85 + i * 147
    X[id] = cx
    d.box(id, cx - 62, 78, 124, 58, label, kind=kind, size=14,
          shape="cylinder" if kind == "donnees" else "rounded")
    d.edge(f"vie-{id}", None, None, p0=(cx, 136), p1=(cx, 640), arrow="none", dashed=True,
           color="#94a3b8", width=1.2)

d.frame("async", 690, 300, 495, 170, "Plus tard, en asynchrone", kind="zone")


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), size=12, **kw)


msg("m1", "pat", "api", 185, "1 · « oui, le récapitulatif est correct »")
msg("m2", "api", "run", 230, "2 · transmet le tour")
msg("m3", "run", "pg", 275, "3 · terminee + événement", color="#4f46e5", width=2.2)
d.text("m3-n", 600, 284, 260, 20, "une transaction", size=12, italic=True, color="#4338ca", align="center")
msg("m4", "rel", "pg", 355, "4 · lit l'outbox")
msg("m5", "rel", "gw", 400, "5 · rédige la synthèse")
msg("m6", "rel", "pg", 445, "6 · synthèse + traité")
msg("m7", "med", "con", 515, "7 · relit la synthèse")
msg("m8", "con", "api", 560, "8 · enregistre la relecture")
msg("m9", "api", "pg", 605, "9 · summary.reviewed", color="#4f46e5", width=2.2)

d.text("note", 30, 655, 1140, 40,
       "La console ne parle jamais directement à PostgreSQL : elle passe par l'API, comme le front patient. Les noms sont ceux des containers du niveau 2.",
       size=14, italic=True, color="#475569")
