from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("D'un strategic theme à un enabler epic livré", 1260, 560, name="Workflow d'un enabler epic")

d.text("sous-titre", 32, 62, 1200, 24,
       "Le parcours d'un enabler epic dans le portfolio Kanban. En violet, les étapes que porte l'architecte d'entreprise.",
       size=14, color="#475569")

W, H = 220, 100
X = [40, 360, 680, 1000]
Y1, Y2 = 140, 340

d.box("theme", X[0], Y1, W, H, "Strategic theme", kind="humain", size=15,
      sub="fixé avec le LPM")
d.box("idee", X[1], Y1, W, H, "Idée d'epic", kind="agent", size=15,
      sub="entrée dans le\nportfolio Kanban")
d.box("case", X[2], Y1, W, H, "Lean business case", kind="agent", size=15,
      sub="hypothèse mesurable,\nimpact sur le patrimoine")
d.box("lpm", X[3], Y1, W, H, "Revue LPM", kind="humain", size=15,
      sub="go ou no-go,\nguardrails du budget")

d.box("features", X[3], Y2, W, H, "Features dans les ART", kind="outil", size=15,
      sub="capacity allocation\nnégociée par train")
d.box("runway", X[2], Y2, W, H, "Runway disponible", kind="service", size=15,
      sub="plateforme, socle,\ntransition stable")
d.box("mesure", X[1], Y2, W, H, "Mesure de l'hypothèse", kind="agent", size=15,
      sub="indicateur du\nLean business case")
d.box("fin", X[0], Y2, W, H, "Fin de l'epic", kind="note", size=15,
      sub="validée : terminé ;\ninvalidée : retiré")

d.edge("e1", "theme", "idee", label="inspire", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "idee", "case", label="instruite en", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e3", "case", "lpm", label="est soumis à", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e4", "lpm", "features", label="go : se découpe en", exit=(0.5, 1), entry=(0.5, 0))
d.edge("e5", "features", "runway", label="construisent", exit=(0, 0.5), entry=(1, 0.5))
d.edge("e6", "runway", "mesure", label="permet de", exit=(0, 0.5), entry=(1, 0.5))
d.edge("e7", "mesure", "fin", label="décide", exit=(0, 0.5), entry=(1, 0.5))

ids = ["theme", "idee", "case", "lpm", "features", "runway", "mesure", "fin"]
for i, id_ in enumerate(ids):
    b = d.boxes[id_]
    d.badge(f"b{i}", b.x, b.y, i + 1)

d.text("note", 32, 490, 1200, 44,
       "Un no-go à l'étape 4, ou une hypothèse invalidée à l'étape 7, retire l'epic du Kanban : c'est un résultat, pas un échec.",
       size=14, italic=True, color="#475569")
