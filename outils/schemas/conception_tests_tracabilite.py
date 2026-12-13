from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Traçabilité vérifiée : tableau d'exemples ↔ tests", 1200, 600, name="Traçabilité exemples-tests")

d.text("sous-titre", 32, 62, 1140, 24,
       "Un contrôle de la suite par défaut lit le tableau tel qu'on l'édite et la liste des tests, puis compare dans les deux sens.",
       size=14, color="#475569")

d.box("tableau", 30, 120, 280, 200, "Tableau d'exemples", kind="donnees", size=16,
      sub="source unique, en Markdown\nrègles R1 à R7\nexemples E1.1 … E7.x\n\npossédé par le responsable produit")
d.box("tests", 890, 120, 280, 200, "Tests d'acceptance", kind="outil", size=16,
      sub="un test par exemple,\nnommé d'après lui :\ne3_1_sept_sur_dix_…\n\npossédés par l'équipe")
d.box("ctrl", 420, 120, 360, 90, "Contrôle de traçabilité", kind="accent", size=16,
      sub=None)
d.text("ctrl-s", 420, 214, 360, 20, "dans la suite par défaut : un échec bloque la fusion", size=13,
       color="#475569", align="center")

d.edge("lit", "tableau", "ctrl", "lit les identifiants", exit=(1, 0.225), entry=(0, 0.5), offset=(0, -14), size=12)
d.edge("liste", "tests", "ctrl", "lit les noms", exit=(0, 0.225), entry=(1, 0.5), offset=(0, -14), size=12)

d.box("c1", 420, 260, 360, 62, "1 · Exemple sans test", kind="risque", size=14,
      sub="ni test, ni entrée en attente : échec")
d.box("c2", 420, 340, 360, 62, "2 · Test orphelin", kind="risque", size=14,
      sub="nommé d'après un exemple qui n'existe plus : échec")
d.box("c3", 420, 420, 360, 78, "3 · Liste d'attente motivée", kind="note", size=14,
      sub="chaque entrée : une raison et une échéance ;\néchéance dépassée ou exemple déjà testé : échec")


d.edge("lien", "tableau", "tests", "même identifiant des deux côtés : E3.1 ↔ e3_1",
       exit=(0.5, 1), entry=(0.5, 1), points=[(170, 530), (1030, 530)], dashed=True, color="#4f46e5", size=13)

d.text("note", 30, 555, 1140, 30,
       "Le contrôle prouve qu'un test existe pour chaque exemple, pas qu'il vérifie bien l'exemple : cela reste le rôle de la revue.",
       size=14, italic=True, color="#475569")
