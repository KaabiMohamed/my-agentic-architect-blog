from schemas import Diagram

d = Diagram("Structured output : un appel, une réparation au plus", 1100, 800, name="Appel structuré")

X = {"uc": 160, "ad": 500, "m": 880}
d.box("uc", 60, 90, 200, 60, "Cas d'usage", kind="service", sub="appelle un port")
d.box("ad", 390, 90, 220, 60, "Adaptateur", kind="service", sub="schéma unique")
d.box("m", 770, 90, 220, 60, "Modèle", kind="agent", sub="via la passerelle LLM")

for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 150), p1=(cx, 770), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "uc", "ad", 200, "1 · demande (port)")
msg("m2", "ad", "m", 245, "2 · messages + schéma strict")
msg("m3", "m", "ad", 290, "3 · sortie JSON", dashed=True)
d.box("n4", 380, 310, 240, 56, "4 · revalidation locale", kind="note", size=14, sub="même schéma, bornes comprises")
msg("m5", "ad", "uc", 395, "5a · valide : objet typé", dashed=True, color="#059669", width=2.2)

d.frame("rep", 30, 425, 1040, 170, "Sinon : une seule réparation", kind="zone")
msg("m6", "ad", "m", 480, "5b · sortie fautive + erreur, « corrige »", color="#d97706", width=2.2)
msg("m7", "m", "ad", 525, "6 · nouvelle sortie", dashed=True)
d.box("n8", 380, 540, 240, 44, "7 · revalidation (valide : 5a)", kind="note", size=14)

d.frame("deg", 30, 610, 1040, 160, "Second échec : chemin dégradé du port appelant", kind="frontiere")
msg("m9", "ad", "uc", 668, "8 · erreur « sortie invalide »", color="#dc2626", width=2.2)
d.box("n10", 50, 685, 300, 70, "9 · chemin dégradé", kind="risque", size=14,
      sub="extraction : slots perdus · guard : échec fermé\nrédaction : réponse de repli fixe")
d.text("note", 545, 655, 310, 100,
       "Chaque appel est mesuré :\nlatence, tokens, version du schéma,\nnombre de réparations.\nUne réparation double la latence.",
       size=13, italic=True, color="#475569")
