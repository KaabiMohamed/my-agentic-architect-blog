from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Injection indirecte : la chaîne d'attaque et les points de coupure", 1160, 630, name="Chaîne d'injection")

ROUGE = "#dc2626"
VERT = "#059669"

# La chaîne d'attaque
Y, H, W = 120, 96, 180
xs = [40, 265, 490, 715, 940]
d.box("contenu", xs[0], Y, W, H, "Contenu piégé", kind="risque", size=14,
      sub="avis d'hôtel, email,\npage web")
d.box("lecture", xs[1], Y, W, H, "Outil de lecture", kind="outil", size=14,
      sub="get_hotel_reviews\nrenvoie le texte brut")
d.box("contexte", xs[2], Y, W, H, "Context window", kind="agent", size=14,
      sub="l'instruction cachée\nest lue comme consigne")
d.box("action", xs[3], Y, W, H, "Action détournée", kind="risque", size=14,
      sub="tool call, lien ou\nimage markdown")
d.box("attaquant", xs[4], Y, W, H, "Domaine attaquant", kind="externe", size=14,
      sub="reçoit PNR, passeport,\nsystem prompt")
for i, (a, b) in enumerate([("contenu", "lecture"), ("lecture", "contexte"), ("contexte", "action"), ("action", "attaquant")]):
    d.edge(f"c{i}", a, b, exit=(1, 0.5), entry=(0, 0.5), color=ROUGE, width=2.2)
for i, x in enumerate(xs):
    d.badge(f"b{i}", x + 18, Y + 18, i + 1)

# La donnée privée, deuxième branche du trifecta
d.box("donnees", 510, 265, 140, 80, "Données privées", kind="donnees", shape="cylinder", size=13,
      sub="dossier, profil")
d.edge("get", "donnees", "contexte", "get_trip", exit=(0.5, 0), entry=(0.5, 1), offset=(34, 0))

# Les contrôles et l'endroit où ils coupent la chaîne
CY, CH, CW = 420, 92, 214
gaps = [(xs[i] + W + xs[i + 1]) / 2 for i in range(4)]
controles = [
    ("k0", "Détection", "classifier à l'ingestion\net sur les résultats\nun signal, pas une preuve", "note"),
    ("k1", "Séparation des contextes", "quarantined LLM : le texte\nn'atteint pas le modèle\nqui choisit les outils", "outil"),
    ("k2", "Least privilege + approval", "scopes étroits, aucun outil\nd'envoi libre, approval\npour l'irréversible", "outil"),
    ("k3", "Filtrage des sorties", "allow-list de domaines,\npas d'image externe,\negress proxy", "outil"),
]
for (id, label, sub, kind), gx in zip(controles, gaps):
    d.box(id, gx - CW / 2, CY, CW, CH, label, kind=kind, size=14, sub=sub)
    d.edge(f"cut-{id}", id, None, p1=(gx, Y + H / 2 + 8), exit=(0.5, 0), dashed=True, color=VERT, width=1.8)

d.text("legende", 40, 530, 600, 20, "En pointillé vert : l'endroit où le contrôle coupe la chaîne.",
       size=12, color="#475569")

d.text("note", 40, 565, 1080, 80,
       "Lethal trifecta : données privées (get_trip) + contenu non fiable (1, 2) + canal vers l'extérieur (4, 5).\n"
       "Retirer une seule des trois branches empêche l'exfiltration ; la détection seule ne retire aucune branche.",
       size=14, italic=True, color="#475569")
