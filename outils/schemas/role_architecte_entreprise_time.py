from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("La rationalisation TIME, du paysage aux epics", 1240, 600, name="Rationalisation TIME")

d.text("sous-titre", 32, 62, 1180, 24,
       "Chaque application est classée selon son adéquation fonctionnelle et technique ; chaque décision a une traduction SAFe.",
       size=14, color="#475569")

d.box("pays", 40, 250, 220, 100, "Paysage applicatif", kind="donnees", shape="cylinder", size=15,
      sub="référentiel EA")
d.box("eval", 330, 250, 220, 100, "Évaluation", kind="agent", size=15,
      sub="adéquation fonctionnelle\net technique")

d.frame("f-dec", 620, 110, 330, 390, "Décision TIME")
dec = [
    ("tol", "Tolerate", "maintien minimal, pas d'epic"),
    ("inv", "Invest", "features du train porteur"),
    ("mig", "Migrate", "enabler epic de migration"),
    ("eli", "Eliminate", "enabler epic de décommissionnement"),
]
for i, (id_, lab, sub) in enumerate(dec):
    d.box(id_, 640, 150 + i * 86, 290, 70, lab, kind="risque" if id_ == "eli" else "service", size=15, sub=sub)

d.box("traj", 1010, 250, 205, 100, "Trajectoire du patrimoine", kind="agent", size=14,
      sub="transitions par PI")

d.edge("e1", "pays", "eval", label="alimente", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "eval", None, label="classe", exit=(1, 0.5), p1=(620, 300))
d.edge("e3", None, "traj", label="planifie", p0=(950, 300), entry=(0, 0.5))
d.edge("e4", "traj", "pays", label="met à jour, à chaque revue", exit=(0.5, 1), entry=(0.5, 1),
       points=[(1115, 540), (150, 540)], dashed=True)

d.badge("b1", 40, 250, 1)
d.badge("b2", 330, 250, 2)
d.badge("b3", 620, 110, 3)
d.badge("b4", 1010, 250, 4)
