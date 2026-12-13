from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Où se situe l'architecte de produit", 1120, 700, name="Rôle de l'architecte solution")

d.text("sous-titre", 32, 62, 1060, 24,
       "Organisation produit en SAFe : un binôme Product Manager et architecte, entre le portefeuille et les équipes.",
       size=14, color="#475569")

# Portefeuille
d.box("ea", 40, 105, 680, 76, "Portefeuille : LPM, architecture d'entreprise", kind="service", size=16,
      sub="strategic themes · standards · enabler epics · cible du SI")

# Binôme produit
d.frame("binome", 40, 222, 680, 128, "Le produit (un ART)", kind="systeme")
d.box("pm", 62, 256, 230, 80, "Product Manager", kind="humain", size=16,
      sub="vision, roadmap, WSJF")
d.box("as", 430, 256, 270, 80, "Architecte du produit", kind="agent", size=17,
      sub="System Architect en SAFe")
d.edge("pm-as", "pm", "as", label="features\n⇄ enablers", exit=(1, 0.5), entry=(0, 0.5),
       start_arrow="block")

d.edge("ea-bin", "ea", None, label="garde-fous, priorités", exit=(0.5, 1), p1=(380, 222))

# Équipes
d.box("dev", 40, 470, 160, 70, "Équipes de dev", kind="outil", size=15, sub="conception, code")
d.box("test", 213, 470, 160, 70, "Test", kind="outil", size=15, sub="qualité, NFR")
d.box("plat", 386, 470, 160, 70, "Plateforme", kind="outil", size=15, sub="socle, outillage")
d.box("run", 560, 470, 160, 70, "Run", kind="outil", size=15, sub="exploitation")

d.edge("as-eq", "as", "test", label="vision, runway, NFR, revues", exit=(0.3, 1), entry=(0.5, 0), at=0.3, offset=(0, -12),
       points=[(511, 420), (293, 420)])
d.edge("as-plat", "as", "plat", exit=(0.3, 1), entry=(0.5, 0), points=[(511, 420), (466, 420)])
d.edge("as-dev", "as", "dev", exit=(0.3, 1), entry=(0.5, 0), points=[(511, 420), (120, 420)])
d.edge("run-as", "run", "as", label="coûts, incidents, obsolescence", exit=(0.5, 0), entry=(0.85, 1),
       points=[(640, 390), (656, 390)], at=-0.6)

d.text("eq-t", 40, 548, 680, 20, "Les équipes construisent et opèrent ; l'architecte arbitre, revoit et outille.",
       size=12, italic=True, color="#475569")

# À côté
d.box("rte", 830, 256, 250, 80, "RTE, Business Owners", kind="humain", size=15,
      sub="cadence du train, valeur, arbitrage")
d.edge("as-rte", "as", "rte", label="risques,\ndépendances", exit=(1, 0.5), entry=(0, 0.5), at=0.0)

d.box("arb", 790, 105, 290, 76, "ARB / design authority", kind="note", size=15,
      sub="variante : mode projet, secteur régulé")
d.edge("ea-arb", "ea", "arb", exit=(1, 0.5), entry=(0, 0.5), dashed=True, arrow="none", color="#94a3b8")

d.box("sa", 790, 470, 290, 70, "Solution Architect (SAFe)", kind="externe", size=15,
      sub="au-dessus : plusieurs ARTs")
d.edge("sa-as", "sa", "as", label="coordonne", exit=(0.5, 0), entry=(1, 0.8), dashed=True, arrow="none",
       color="#94a3b8", points=[(935, 390), (765, 390), (765, 320)], at=-0.5)

d.text("note", 40, 620, 1040, 44,
       "L'architecte de produit répond de l'architecture d'un produit dans la durée : cible, chantiers, delivery et run.\n"
       "Le Solution Architect de SAFe n'existe que si plusieurs trains livrent une même grande solution.",
       size=14, italic=True, color="#475569")
