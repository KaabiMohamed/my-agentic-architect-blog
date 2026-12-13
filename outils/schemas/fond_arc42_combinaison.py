from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("TOGAF, C4 et ADR alimentent le dossier arc42", 1080, 420, name="arc42 combinaison")

d.box("togaf", 60, 90, 260, 76, "TOGAF", kind="externe", sub="principes, cible, contraintes")
d.box("c4", 60, 195, 260, 70, "Diagrammes C4", kind="outil")
d.box("adr", 60, 295, 260, 70, "ADR", kind="donnees")
d.box("arc42", 760, 170, 260, 110, "Dossier arc42", kind="agent", size=18)

d.edge("t", "togaf", "arc42", "alimente la section 2", exit=(1, 0.5), entry=(0, 0.2),
       points=[(560, 128), (560, 192)], at=-0.35, offset=(0, -14))
d.edge("c", "c4", "arc42", "remplissent les sections 3, 5, 6, 7", exit=(1, 0.5), entry=(0, 0.5), offset=(-40, -14))
d.edge("r", "adr", "arc42", "remplissent la section 9", exit=(1, 0.5), entry=(0, 0.8),
       points=[(560, 330), (560, 258)], at=-0.35, offset=(0, -14))

d.text("note", 40, 390, 1000, 24,
       "TOGAF cadre, C4 dessine, les ADR justifient ; arc42 range le tout.",
       size=14, italic=True, color="#475569")
