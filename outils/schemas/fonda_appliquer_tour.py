from schemas import Diagram

d = Diagram("Le domaine dispose : appliquer un tour", 1120, 880, name="Appliquer un tour")

X = {"n": 150, "uc": 480, "ag": 860}
d.box("n", 50, 90, 200, 60, "Nœud apply_turn", kind="service", sub="graphe du tour")
d.box("uc", 370, 90, 220, 60, "Cas d'usage", kind="service", sub="couche application")
d.box("ag", 740, 90, 240, 60, "Agrégat PreConsultation", kind="service", sub="domaine pur")

for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 150), p1=(cx, 790), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "n", "uc", 200, "1 · propositions + messages du patient")
msg("m2", "uc", "ag", 245, "2 · charger, puis appliquer le tour")

d.box("s3", 700, 270, 320, 70, "3 · statut « en cours » ?", kind="risque", size=14,
      sub="sinon : progression refusée\n(suspendue_red_flag, terminée, expirée)")
d.box("s4", 700, 360, 320, 70, "4 · valider chaque proposition", kind="note", size=14,
      sub="type, bornes, liste fermée, preuve\n→ acceptations et refus motivés")
d.box("s5", 700, 450, 320, 56, "5 · enregistrer les slots acceptés", kind="note", size=14)
d.box("s6", 700, 526, 320, 70, "6 · règle de complétion", kind="note", size=14,
      sub="aucun slot obligatoire manquant ?")
d.box("s7", 700, 616, 320, 76, "7 · terminer l'étape", kind="outil", size=14,
      sub="émet step.completed\npasse à l'étape suivante")

d.edge("c34", "s3", "s4", exit=(0.5, 1), entry=(0.5, 0))
d.edge("c45", "s4", "s5", exit=(0.5, 1), entry=(0.5, 0))
d.edge("c56", "s5", "s6", exit=(0.5, 1), entry=(0.5, 0))
d.edge("c67", "s6", "s7", "oui", exit=(0.5, 1), entry=(0.5, 0), offset=(18, 0))

msg("m8", "ag", "uc", 730, "8 · acceptés, refus, étape terminée ?", dashed=True)
msg("m9", "uc", "n", 770, "9 · résultat, agrégat enregistré", dashed=True)

d.text("note", 40, 810, 1040, 50,
       "Le modèle n'intervient pas ici : il a déjà proposé, et aucun champ de sa proposition ne dit « étape terminée ».\nLa transition a une cause lisible : tous les slots obligatoires sont acceptés avec preuve.",
       size=13, italic=True, color="#475569")
