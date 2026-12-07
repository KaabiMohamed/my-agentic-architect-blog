from schemas import Diagram

d = Diagram("Assistant de pré-consultation · C4 niveau 1 : system context", 940, 620, name="C4 context pré-consultation")

d.box("patient", 40, 245, 150, 80, "Patient", kind="humain", sub="avant son\nrendez-vous")
d.box("assistant", 300, 225, 240, 120, "Assistant de\npré-consultation", kind="agent", size=17,
      sub="le système qu'on conçoit")
d.box("llm", 700, 95, 200, 76, "Modèle de langage", kind="externe", size=15, sub="via un model gateway\nopen-weight en local")
d.box("agenda", 700, 247, 200, 76, "Agenda du cabinet", kind="externe", size=15, sub="rendez-vous\nexistant, hors périmètre")
d.box("identite", 700, 400, 200, 76, "Identité patient", kind="externe", size=15, sub="existant")
d.box("medecin", 250, 460, 160, 76, "Médecin", kind="humain", sub="relit la synthèse\net les escalades")
d.box("cabinet", 440, 460, 170, 76, "Secrétariat", kind="humain", sub="notifié en cas\nde red flag")
d.box("urgences", 40, 460, 150, 76, "Urgences", kind="externe", size=15, sub="15 ou 112")

d.edge("e1", "patient", "assistant", "converse", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "assistant", "llm", "extraction, rédaction,\nguards", exit=(1, 0.2), entry=(0, 0.5),
       points=[(620, 249), (620, 133)], at=0.0, offset=(0, 0))
d.edge("e3", "assistant", "agenda", "rendez-vous lié", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e4", "assistant", "identite", "identifie", exit=(1, 0.8), entry=(0, 0.5),
       points=[(620, 321), (620, 438)], at=0.75, offset=(0, -13))
d.edge("e5", "assistant", "medecin", exit=(0.125, 1), entry=(0.5, 0))
d.edge("e6", "assistant", "cabinet", exit=(0.9375, 1), entry=(0.5, 0))
d.edge("e7", "patient", "urgences", "message fixe\nsi red flag", exit=(0.5, 1), entry=(0.5, 0), dashed=True)

d.text("note", 40, 570, 860, 30,
       "L'assistant recueille et met en forme ; il ne pose aucun diagnostic. Le médecin relit, le code décide de l'escalade.",
       size=14, italic=True, color="#475569")
