from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Une décision d'architecture, de la question au contrôle", 1220, 650,
            name="Architecte solution, une décision d'architecture")

d.text("sous-titre", 32, 62, 1160, 24,
       "Le rayon d'impact choisit la revue : advice process pour le réversible, ARB pour l'irréversible ou la dérogation.",
       size=14, color="#475569")

W, H, Y = 190, 96, 212
d.box("q", 40, Y, W, H, "Question d'une équipe", kind="outil", sub="un choix qui dépasse\nun composant")
d.box("opt", 310, Y, W, H, "Options chiffrées", kind="agent", sub="coût, risque,\nréversibilité")
d.box("adr", 580, Y, W, H, "ADR proposé", kind="agent", sub="contexte, options,\nrecommandation")

d.frame("revue", 900, 110, 260, 300, "Revue", kind="groupe")
d.box("adv", 920, 150, 220, 90, "Advice process", kind="agent", sub="l'équipe décide\naprès consultation")
d.box("arb", 920, 300, 220, 90, "ARB", kind="note", sub="le comité décide,\ndossier et remédiation")

d.box("mo", 920, 470, 220, 96, "Mise en œuvre", kind="outil", sub="ADR accepté,\nversionné dans le dépôt")
d.box("ff", 580, 470, W, H, "Fitness function", kind="agent", sub="contrôle automatique\ndans le pipeline")

for i, (bx, by) in enumerate([(40, Y), (310, Y), (580, Y), (1152, 110), (920, 470), (580, 470)]):
    d.badge(f"b{i + 1}", bx + 4, by + 4, i + 1)

d.edge("q-opt", "q", "opt", label="sollicite", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16), size=12)
d.edge("opt-adr", "opt", "adr", label="consigne", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16), size=12)
d.edge("adr-adv", "adr", "adv", label="réversible", exit=(1, 0.5), entry=(0, 0.5),
       points=[(810, 260), (810, 195)], at=0.55, size=12)
d.edge("adr-arb", "adr", "arb", label="irréversible", exit=(1, 0.5), entry=(0, 0.5),
       points=[(810, 260), (810, 345)], at=0.55, size=12)
d.edge("adv-mo", "adv", "mo", label="décide", exit=(1, 0.5), entry=(1, 0.5),
       points=[(1185, 195), (1185, 518)], size=12)
d.edge("arb-mo", "arb", "mo", label="valide", exit=(0.5, 1), entry=(0.5, 0), size=12)
d.edge("mo-ff", "mo", "ff", label="outille", exit=(0, 0.5), entry=(1, 0.5), offset=(0, -16), size=12)
d.edge("ff-q", "ff", "q", label="signale une dérive", exit=(0, 0.5), entry=(0.5, 1),
       points=[(135, 518)], dashed=True, at=-0.1, size=12)

d.text("note", 40, 590, 1140, 44,
       "L'architecte facilite et tient le registre ; il porte au comité les décisions qui engagent le portefeuille.",
       size=14, italic=True, color="#475569")
