from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("La boucle d'agent dans un workflow : bornée, en lecture seule", 1220, 590, name="Boucle d'agent durable")

d.box("debut", 20, 150, 120, 50, "Cas de\ndisruption", kind="externe", shape="ellipse", size=13)
d.box("garde", 180, 140, 190, 70, "Tour suivant ?", kind="service", size=15, sub="compteur du workflow\nborne fixée par le code")
d.box("modele", 420, 140, 200, 70, "Appel du modèle", kind="agent", size=15, sub="activity\nréponse enregistrée")
d.box("tri", 670, 140, 200, 70, "Que demande le modèle ?", kind="service", size=14, sub="branchement sur le résultat")
d.box("attente", 980, 140, 210, 70, "Attente du voyageur", kind="humain", size=15, sub="signal ou timer durable\npuis saga écrite en code")

d.box("store", 370, 320, 200, 76, "Store de conversation", kind="donnees", shape="cylinder", size=14, sub="le contexte passe\npar référence")
d.box("lecture", 670, 320, 200, 70, "Outils de lecture", kind="outil", size=15, sub="une activity par appel")
d.box("escalade", 980, 320, 210, 70, "Escalade vers un humain", kind="risque", size=14, sub="outil d'écriture demandé\nou tours épuisés")

d.edge("e0", "debut", "garde", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e1", "garde", "modele", "oui", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -12))
d.edge("e2", "modele", "tri", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e3", "tri", "attente", "proposition\nfinale", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -26))
d.edge("e4", "tri", "lecture", "outils de\nlecture", exit=(0.5, 1), entry=(0.5, 0), offset=(42, 0))
d.edge("e5", "tri", "escalade", "outil d'écriture", exit=(0.9, 1), entry=(0.2, 0), offset=(30, 0), color="#dc2626")
d.edge("e6", "lecture", "garde", "tour suivant", exit=(0.5, 1), entry=(0.5, 1),
       points=[(770, 450), (275, 450)], at=0.0)
d.edge("e7", "garde", "escalade", "borne atteinte", exit=(0.5, 0), entry=(1, 0.5),
       points=[(275, 105), (1205, 105), (1205, 355)], at=-0.2, color="#dc2626")
d.edge("r1", "modele", "store", exit=(0.5, 1), entry=(0.75, 0), dashed=True, start_arrow="block")
d.edge("r2", "lecture", "store", "résultat", exit=(0, 0.5), entry=(1, 0.5), dashed=True, offset=(0, -12))

d.box("l1", 300, 480, 150, 36, "Activity", kind="agent", size=13)
d.box("l2", 465, 480, 190, 36, "Code du workflow", kind="service", size=13)
d.box("l3", 670, 480, 150, 36, "Humain", kind="humain", size=13)
d.box("l4", 835, 480, 150, 36, "Sortie de boucle", kind="risque", size=13)

d.text("note", 20, 538, 1180, 40,
       "Au rejeu, chaque réponse du modèle et chaque résultat d'outil sont relus depuis l'historique : le modèle n'est pas rappelé.\n"
       "Aucune écriture dans la boucle : une écriture demandée par le modèle la fait sortir, l'écriture engageante vient après l'accord.",
       size=14, italic=True, color="#475569")
