from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Prompt injection indirecte : la chaîne d'attaque et ses maillons cassés", 1140, 580, name="Chaîne d'injection")

etapes = [
    ("a1", "Dépôt", "un texte caché dans un email,\nun PDF ou une description\nd'hôtel"),
    ("a2", "Lecture", "le voyageur demande\nun résumé : l'assistant\nlit le contenu"),
    ("a3", "Détournement", "le modèle suit la consigne :\nautre offre, autre voyageur,\nenvoi de données"),
    ("a4", "Tool call", "create_booking ou\nlecture du profil,\navec un token valide"),
    ("a5", "Effet", "réservation non voulue,\nfuite de PII,\nfacture d'inférence"),
]
controles = [
    ("c1", "Hors périmètre", "la plateforme ne contrôle\nni la boîte mail\nni le web"),
    ("c2", "Donnée, pas consigne", "sorties d'outils structurées,\nchamps texte bornés,\npas d'URL arbitraire"),
    ("c3", "Least privilege", "trips.book non accordé\npar défaut ; aucun outil\npour contact ou paiement"),
    ("c4", "Contrôles serveur", "schéma strict, références,\nexpectedPrice, approval\nsur l'empreinte"),
    ("c5", "Détection, reprise", "audit, alertes, kill switch,\nquotas, annulation\npar compensation"),
]
for i, ((aid, al, asub), (cid, cl, csub)) in enumerate(zip(etapes, controles)):
    x = 30 + i * 220
    d.box(aid, x, 110, 200, 120, al, kind="risque", size=15, sub=asub)
    d.box(cid, x, 330, 200, 120, cl, kind="externe" if i == 0 else "outil", size=15, sub=csub)
    d.badge(f"n{i}", x + 18, 110, i + 1)
    d.edge(f"v{i}", cid, aid, {1: "réduit", 2: "borne l'effet", 3: "casse le maillon", 4: "limite l'impact"}.get(i),
           exit=(0.5, 0), entry=(0.5, 1), dashed=True, color="#059669" if i else "#94a3b8")
for i in range(4):
    d.edge(f"h{i}", etapes[i][0], etapes[i + 1][0], exit=(1, 0.5), entry=(0, 0.5), color="#dc2626")

d.text("r1", 30, 80, 600, 20, "Ce que fait l'attaquant", size=13, bold=True, color="#dc2626")
d.text("r2", 30, 465, 600, 20, "Ce que fait la plateforme", size=13, bold=True, color="#059669")
d.text("note", 30, 510, 1080, 60,
       "Le maillon 3 ne se casse pas de façon fiable : un modèle peut toujours être convaincu.\n"
       "La défense décisive est au maillon 4, dans le code, après le modèle ; le maillon 5 limite l'impact de ce qui passe.",
       size=14, italic=True, color="#475569")
