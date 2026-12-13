from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Le service de domaine qui valide les slots proposés", 1180, 470, name="Validation des slots")

d.text("sous-titre", 32, 62, 1100, 24,
       "Chaque slot proposé par le modèle passe deux contrôles. Fonction pure : elle trie, elle ne lève pas d'exception.",
       size=14, color="#475569")

d.box("entree", 30, 130, 200, 90, "Slots proposés", kind="agent", size=15,
      sub="+ étape courante\n+ messages du patient")
d.box("c1", 300, 130, 230, 90, "Slot attendu\nà cette étape ?", kind="service", size=15)
d.box("c2", 600, 130, 270, 90, "Citation présente dans\nles messages du patient ?", kind="service", size=15,
      sub="casse, ponctuation ignorées ;\nnombres en lettres convertis")
d.box("ok", 950, 130, 200, 90, "Accepté", kind="outil", size=16, sub="l'agrégat l'enregistre")

d.box("r1", 300, 290, 230, 70, "Refus motivé", kind="risque", size=15, sub="« slot inconnu pour l'étape »")
d.box("r2", 600, 290, 270, 70, "Refus motivé", kind="risque", size=15, sub="« citation absente des messages »")
d.box("suite", 950, 290, 200, 70, "Rédacteur du\ntour suivant", kind="agent", size=14, sub="relance le patient")

d.edge("e1", "entree", "c1", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "c1", "c2", "oui", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -12))
d.edge("e3", "c2", "ok", "oui", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -12))
d.edge("n1", "c1", "r1", "non", exit=(0.5, 1), entry=(0.5, 0), offset=(18, 0))
d.edge("n2", "c2", "r2", "non", exit=(0.5, 1), entry=(0.5, 0), offset=(18, 0))
d.edge("s2", "r2", "suite", exit=(1, 0.5), entry=(0, 0.5))
d.edge("s1", "r1", "suite", exit=(0.5, 1), entry=(0.5, 1), points=[(415, 395), (1050, 395)])

d.text("note", 30, 415, 1120, 40,
       "Un slot refusé n'interrompt pas le tour : la proposition du modèle a le droit d'être mauvaise. L'étape reste incomplète tant qu'un slot obligatoire manque.",
       size=13, italic=True, color="#475569")
