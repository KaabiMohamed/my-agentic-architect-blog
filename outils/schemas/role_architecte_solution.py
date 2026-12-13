from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Où se situe l'architecte solution", 1120, 660, name="Rôle de l'architecte solution")

d.text("sous-titre", 32, 62, 1060, 24,
       "Du portefeuille au code : chaque couche reçoit des garde-fous de la couche du dessus et détaille son propre périmètre.",
       size=14, color="#475569")

# Pile centrale
d.box("ea", 40, 105, 680, 80, "Architecture d'entreprise", kind="service", size=17,
      sub="portefeuille · principes, standards, cartographie, cible")
d.box("as", 40, 235, 680, 90, "Architecte solution", kind="agent", size=18,
      sub="une solution, plusieurs systèmes · HLD, ADR, exigences non fonctionnelles, transition")
d.box("al", 40, 395, 330, 80, "Architectes logiciel", kind="service", size=16,
      sub="LLD · un système, près du code")
d.box("at", 390, 395, 330, 80, "Architectes techniques", kind="service", size=16,
      sub="LLD · plateforme, infrastructure")
d.box("eq1", 40, 525, 330, 64, "Équipes produit", kind="outil", size=15, sub="construisent et opèrent")
d.box("eq2", 390, 525, 330, 64, "Équipes plateforme", kind="outil", size=15, sub="socle, outillage, exploitation")

d.edge("ea-as", "ea", "as", label="garde-fous, cible", exit=(0.5, 1), entry=(0.5, 0))
d.edge("as-al", "as", "al", label="HLD, ADR", exit=(0.2426, 1), entry=(0.5, 0), at=0.3)
d.edge("as-at", "as", "at", label="HLD, ADR", exit=(0.7574, 1), entry=(0.5, 0), at=0.3)
d.edge("al-eq1", "al", "eq1", exit=(0.5, 1), entry=(0.5, 0))
d.edge("at-eq2", "at", "eq2", exit=(0.5, 1), entry=(0.5, 0))

# Frontière HLD / LLD
d.edge("hld", None, None, p0=(40, 352), p1=(720, 352), arrow="none", dashed=True, color="#94a3b8", width=1.2)
d.text("hld-t", 560, 336, 160, 18, "frontière HLD / LLD", size=12, italic=True, color="#475569", align="right")

# À côté : comité et produit
d.box("arb", 790, 105, 290, 80, "ARB / design authority", kind="note", size=16,
      sub="revue, décision, dérogation")
d.box("po", 790, 395, 290, 80, "Product owner, métier", kind="humain", size=16,
      sub="besoin, priorités, budget")

d.edge("ea-arb", "ea", "arb", exit=(1, 0.5), entry=(0, 0.5), dashed=True, arrow="none", color="#94a3b8")
d.edge("as-arb", "as", "arb", label="dossier ⇄ décision", exit=(1, 0.3), entry=(0.5, 1),
       points=[(935, 262)], start_arrow="block", at=-0.35)
d.edge("as-po", "as", "po", label="options, coûts ⇄ besoin", exit=(1, 0.7), entry=(0.5, 0),
       points=[(935, 298)], start_arrow="block", at=-0.35)

d.text("note", 40, 612, 1040, 24,
       "L'architecte solution répond d'une solution entière ; le détail de chaque système revient aux architectes logiciel et techniques.",
       size=14, italic=True, color="#475569")
