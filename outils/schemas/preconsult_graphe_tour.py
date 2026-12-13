from schemas import Diagram

TYPE_SCHEMA = "etats"

d = Diagram("Assistant de pré-consultation · le graphe d'un tour", 1220, 590, name="Graphe du tour")

d.text("sous-titre", 32, 62, 1100, 24,
       "LangGraph : état typé, checkpointer PostgreSQL, un thread par pré-consultation.",
       size=14, color="#475569")

d.box("debut", 20, 155, 110, 50, "Message\ndu patient", kind="externe", shape="ellipse", size=13)
d.box("input", 175, 145, 170, 70, "input_guard", kind="agent", size=15, sub="rapide, puis approfondi\nsi ambiguous")
d.box("extract", 405, 145, 150, 70, "extract_slots", kind="agent", size=15, sub="slots + preuves")
d.box("apply", 615, 145, 150, 70, "apply_turn", kind="service", size=15, sub="validate_slots")
d.box("write", 825, 145, 150, 70, "write_reply", kind="agent", size=15, sub="réponse seule")
d.box("reply", 1035, 145, 150, 70, "reply_guard", kind="agent", size=15, sub="output guard")

d.box("escalate", 175, 320, 170, 80, "escalate", kind="risque", size=15, sub="message fixe : 15 ou 112\nred_flag.detected")
d.box("fin-esc", 185, 455, 150, 46, "Fin du tour", kind="externe", shape="ellipse", size=13)
d.box("repli", 825, 320, 150, 70, "Réponse de\nrepli fixe", kind="risque", size=14)
d.box("fin", 1035, 330, 150, 50, "Fin du tour", kind="externe", shape="ellipse", size=13)

d.edge("t0", "debut", "input", exit=(1, 0.5), entry=(0, 0.5))
d.edge("t1", "input", "extract", "none", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("t2", "extract", "apply", exit=(1, 0.5), entry=(0, 0.5))
d.edge("t3", "apply", "write", exit=(1, 0.5), entry=(0, 0.5))
d.edge("t4", "write", "reply", exit=(1, 0.5), entry=(0, 0.5))
d.edge("t5", "input", "escalate", "red_flag, ou guard\nen panne (échec fermé)", exit=(0.5, 1), entry=(0.5, 0),
       offset=(95, 0))
d.edge("t6", "escalate", "fin-esc", exit=(0.5, 1), entry=(0.5, 0))
d.edge("t7", "reply", "fin", "conforme", exit=(0.5, 1), entry=(0.5, 0), offset=(40, 0))
d.edge("t8", "reply", "repli", "non conforme", exit=(0.15, 1), entry=(0.5, 0),
       points=[(1057.5, 275), (900, 275)], at=0.1, offset=(0, -12))
d.edge("t9", "repli", "fin", exit=(1, 0.5), entry=(0, 0.5))

d.text("apply-note", 590, 230, 200, 40, "étape terminée seulement si\ntous les slots ont une preuve",
       size=13, color="#475569", align="center")
d.text("esc-note", 365, 340, 280, 40, "parcours suspendu jusqu'à\nlevée par un humain",
       size=13, color="#475569")

d.box("l1", 560, 460, 170, 40, "Appel au modèle", kind="agent", size=13)
d.box("l2", 745, 460, 170, 40, "Code déterministe", kind="service", size=13)
d.box("l3", 930, 460, 230, 40, "Message fixe, non généré", kind="risque", size=13)

d.text("note", 40, 540, 1140, 30,
       "Le modèle propose des slots et un texte ; le code valide, fait progresser l'étape et décide de l'escalade.",
       size=14, italic=True, color="#475569")
