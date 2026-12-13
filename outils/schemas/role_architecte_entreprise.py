from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("L'architecte d'entreprise dans un portefeuille SAFe", 1120, 860, name="Rôle de l'architecte d'entreprise")

d.text("sous-titre", 32, 62, 1060, 24,
       "Des strategic themes aux trains : l'architecte d'entreprise porte la vision technologique et les enabler epics, pas la conception de chaque produit.",
       size=14, color="#475569")

# Bande 1 : stratégie
d.frame("f-strat", 30, 100, 760, 125, "Stratégie (avec le Lean Portfolio Management)")
d.box("themes", 60, 140, 300, 66, "Strategic themes", kind="humain", size=16,
      sub="objectifs du portefeuille")
d.box("cap", 440, 140, 320, 66, "Carte des capacités", kind="agent", size=16,
      sub="ce que l'entreprise doit savoir faire")
d.edge("themes-cap", "themes", "cap", label="traduits en", exit=(1, 0.5), entry=(0, 0.5))

# Bande 2 : portefeuille
d.frame("f-port", 30, 255, 760, 135, "Portefeuille : portfolio Kanban")
d.box("biz", 60, 300, 220, 70, "Business epics", kind="service", size=15,
      sub="Lean business case")
d.box("ena", 300, 300, 220, 70, "Enabler epics", kind="agent", size=15,
      sub="l'architecte d'entreprise,\nsouvent Epic Owner")
d.box("guard", 540, 300, 220, 70, "Lean budgets", kind="service", size=15,
      sub="guardrails, capacity allocation")
d.edge("cap-port", "cap", None, label="éclaire", exit=(0.5, 1), p1=(600, 255), at=0.1)

# Bande 3 : trajectoire
d.frame("f-traj", 30, 420, 760, 115, "Vision technologique et trajectoire")
d.box("road", 60, 460, 700, 56, "Architectural runway du portefeuille, trajectoire du patrimoine", kind="service", size=15,
      sub="tolérer, investir, migrer, éliminer ; transitions stables")
d.edge("ena-road", "ena", "road", label="construisent", exit=(0.5, 1), entry=(0.5, 0))

# Bande 4 : trains
d.frame("f-trains", 30, 570, 760, 135, "Produits et trains")
d.box("art1", 60, 612, 220, 72, "ART A", kind="outil", size=15, sub="System Architect")
d.box("art2", 300, 612, 220, 72, "ART B", kind="outil", size=15, sub="System Architect")
d.box("st", 540, 612, 220, 72, "Solution Train", kind="outil", size=15, sub="Solution Architect,\nplusieurs ART")
d.edge("road-trains", "road", None, label="principes, NFR, runway", exit=(0.3, 1), p1=(270, 570), at=0.1)
d.edge("trains-road", None, "road", label="trajectoires produit", p0=(560, 570), entry=(0.71, 1), at=0.1, dashed=True)

# Garde-fous
d.frame("f-garde", 820, 100, 270, 605, "Garde-fous")
d.box("princ", 840, 140, 230, 76, "Principes et standards", kind="note", size=15,
      sub="énoncé, justification,\nimplications")
d.box("plat", 840, 250, 230, 76, "Plateformes communes", kind="outil", size=15,
      sub="standards devenus\ncapacités en self-service")
d.box("ref", 840, 365, 230, 92, "Référentiel EA", kind="donnees", shape="cylinder", size=15,
      sub="inventaires, dépendances,\ncycle de vie, dérogations")
d.box("reg", 840, 500, 230, 66, "Risque, conformité", kind="externe", size=15,
      sub="DORA, BCE, AI Act")
d.box("arb", 840, 612, 230, 72, "Revue d'architecture", kind="note", size=15,
      sub="irréversible, transverse,\ncoûteux ; dérogations")

d.edge("princ-strat", "princ", None, exit=(0, 0.5), p1=(790, 178), dashed=True)
d.edge("reg-ref", "reg", "ref", label="cartographies exigées", exit=(0.5, 0), entry=(0.5, 1), at=0.0)
d.edge("arb-st", "arb", "st", label="revue", exit=(0, 0.5), entry=(1, 0.5), start_arrow="block")

# Horizon
d.edge("horizon", None, None, p0=(60, 760), p1=(760, 760), color="#4f46e5", width=2.2)
d.text("h0", 60, 770, 200, 20, "PI en cours", size=13, color="#475569")
d.text("h1", 310, 770, 200, 20, "quelques PI : runway", size=13, color="#475569", align="center")
d.text("h2", 560, 770, 200, 20, "vision à 3–5 ans", size=13, bold=True, color="#4338ca", align="right")
d.text("h-lib", 820, 750, 270, 20, "horizon de la vision technologique", size=13, italic=True, color="#475569")

d.text("note", 32, 812, 1060, 24,
       "L'architecte d'entreprise répond de la cohérence du portefeuille ; chaque train conçoit son produit avec son architecte, sous ces garde-fous.",
       size=14, italic=True, color="#475569")
