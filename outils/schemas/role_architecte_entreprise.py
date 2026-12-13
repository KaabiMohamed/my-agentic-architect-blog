from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Le périmètre de l'architecte d'entreprise", 1120, 820, name="Rôle de l'architecte d'entreprise")

d.text("sous-titre", 32, 62, 1060, 24,
       "De la stratégie au portefeuille, puis aux initiatives : l'architecte d'entreprise fixe les règles et la cible, pas la conception de chaque solution.",
       size=14, color="#475569")

# Bandes du périmètre
d.frame("f-strat", 30, 100, 760, 125, "Stratégie")
d.box("obj", 60, 140, 280, 66, "Objectifs métier", kind="humain", size=16,
      sub="direction, transformation")
d.box("cap", 440, 140, 320, 66, "Carte des capacités", kind="agent", size=16,
      sub="ce que l'entreprise doit savoir faire")
d.edge("obj-cap", "obj", "cap", label="réalisés par", exit=(1, 0.5), entry=(0, 0.5))

d.frame("f-port", 30, 255, 760, 125, "Portefeuille")
d.box("app", 60, 295, 220, 66, "Paysage applicatif", kind="service", size=15, sub="applications, flux")
d.box("data", 300, 295, 220, 66, "Données", kind="service", size=15, sub="objets, sources de vérité")
d.box("tech", 540, 295, 220, 66, "Technologie", kind="service", size=15, sub="plateformes, cycle de vie")
d.edge("cap-port", "cap", None, label="soutenues par", exit=(0.5, 1), p1=(600, 255), at=0.1)

d.frame("f-cible", 30, 410, 760, 115, "Cible et feuille de route")
d.box("road", 60, 450, 700, 56, "Architecture cible, transitions, feuille de route", kind="service", size=16,
      sub="rationalisation du parc : tolérer, investir, migrer, éliminer")
d.edge("port-road", "data", "road", label="existant → cible", exit=(0.5, 1), entry=(0.5, 0))

d.frame("f-init", 30, 560, 760, 125, "Initiatives")
d.box("i1", 60, 600, 220, 66, "Initiative A", kind="outil", size=15, sub="→ architecte solution")
d.box("i2", 300, 600, 220, 66, "Initiative B", kind="outil", size=15, sub="→ architecte solution")
d.box("i3", 540, 600, 220, 66, "Initiative C", kind="outil", size=15, sub="→ architecte solution")
d.edge("road-init", "road", None, label="lance et cadre", exit=(0.5, 1), p1=(410, 560), at=0.1)

# Garde-fous
d.frame("f-garde", 820, 100, 270, 585, "Garde-fous")
d.box("princ", 840, 140, 230, 76, "Principes et standards", kind="note", size=15,
      sub="énoncé, justification,\nimplications")
d.box("ref", 840, 285, 230, 92, "Référentiel EA", kind="donnees", shape="cylinder", size=15,
      sub="inventaires, dépendances,\nregistres")
d.box("reg", 840, 450, 230, 70, "Risque, conformité", kind="externe", size=15,
      sub="DORA, BCE, AI Act")
d.box("arb", 840, 600, 230, 66, "Architecture board", kind="note", size=15,
      sub="revue, dérogations")

d.edge("princ-strat", "princ", None, exit=(0, 0.5), p1=(790, 178), dashed=True)
d.edge("tech-ref", "tech", "ref", exit=(1, 0.5), entry=(0, 0.4), dashed=True, arrow="none", color="#94a3b8")
d.edge("reg-ref", "reg", "ref", label="cartographies exigées", exit=(0.5, 0), entry=(0.5, 1), at=0.0)
d.edge("arb-i3", "arb", "i3", label="revue", exit=(0, 0.5), entry=(1, 0.5), start_arrow="block")

# Horizon
d.edge("horizon", None, None, p0=(60, 730), p1=(760, 730), color="#4f46e5", width=2.2)
d.text("h0", 60, 740, 200, 20, "aujourd'hui", size=13, color="#475569")
d.text("h1", 310, 740, 200, 20, "transitions", size=13, color="#475569", align="center")
d.text("h2", 560, 740, 200, 20, "cible à 3–5 ans", size=13, bold=True, color="#4338ca", align="right")
d.text("h-lib", 820, 720, 270, 20, "horizon de la feuille de route", size=13, italic=True, color="#475569")

d.text("note", 32, 778, 1060, 24,
       "L'architecte d'entreprise répond de la cohérence du portefeuille ; chaque initiative est conçue par un architecte solution sous ces garde-fous.",
       size=14, italic=True, color="#475569")
