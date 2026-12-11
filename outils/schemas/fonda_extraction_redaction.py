from schemas import Diagram

d = Diagram("Extraction puis rédaction : un tour en deux appels", 1180, 740, name="Extraction puis rédaction")

X = {"g": 150, "m": 450, "dom": 760, "red": 1040}
d.box("g", 50, 90, 200, 60, "Graphe du tour", kind="service", sub="orchestration")
d.box("m", 340, 90, 220, 60, "Modèle · extraction", kind="agent", sub="prompt court, température 0")
d.box("dom", 660, 90, 200, 60, "Domaine", kind="service", sub="agrégat PreConsultation")
d.box("red", 930, 90, 220, 60, "Modèle · rédaction", kind="agent", sub="prompt d'étape")

for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 150), p1=(cx, 595), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


d.frame("f1", 20, 170, 1140, 150, "1 · Extraction (sautée si aucun slot manquant)", kind="zone")
msg("m1", "g", "m", 230, "messages du patient + slots de l'étape")
msg("m2", "m", "g", 280, "faits proposés, avec preuves", dashed=True)

d.frame("f2", 20, 335, 1140, 120, "2 · Validation par le code", kind="zone")
msg("m3", "g", "dom", 390, "appliquer les propositions")
msg("m4", "dom", "g", 430, "slots acceptés + refus motivés", dashed=True)

d.frame("f3", 20, 470, 1140, 120, "3 · Rédaction", kind="zone")
msg("m5", "g", "red", 525, "contexte d'étape + slots acceptés + refus")
msg("m6", "red", "g", 565, "réponse au patient", dashed=True)

d.box("p1", 40, 620, 520, 90, "Extraction en panne : le tour continue", kind="note", size=14,
      sub="aucun slot ce tour-là ; la réponse part quand même\net redemandera au tour suivant")
d.box("p2", 600, 620, 540, 90, "Rédaction en panne : réponse de repli fixe", kind="risque", size=14,
      sub="rien à afficher sans elle ;\nle graphe envoie un message fixe, non généré")
