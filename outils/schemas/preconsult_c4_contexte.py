"""Assistant de pré-consultation : diagramme de contexte C4."""
import c4

TYPE_SCHEMA = "contexte"

d = c4.diagramme("contexte", "Assistant de pré-consultation", 1080, 700, name="C4 context pré-consultation")

c4.personne(d, "patient", 30, 235, "Patient", "avant son rendez-vous", w=170, h=90)
c4.systeme(d, "assistant", 380, 220, "Assistant de pré-consultation", "le système qu'on conçoit",
           w=260, h=120, size=16)

c4.systeme(d, "llm", 820, 60, "Modèle de langage", "open-weight en local, via un model gateway",
           externe=True, w=230, h=100)
c4.systeme(d, "agenda", 820, 230, "Agenda du cabinet", "rendez-vous existant, hors périmètre",
           externe=True, w=230, h=100)
c4.systeme(d, "identite", 820, 400, "Identité patient", "existant", externe=True, w=230, h=90)

c4.systeme(d, "urgences", 30, 470, "Urgences", "15 ou 112", externe=True, w=170, h=90)
c4.personne(d, "medecin", 360, 470, "Médecin", "relit la synthèse et les escalades", w=170, h=90)
c4.personne(d, "cabinet", 550, 470, "Secrétariat", "notifié en cas de red flag", w=170, h=90)

c4.relation(d, "e1", "patient", "assistant", "converse", exit=(1, 0.5), entry=(0, 0.5), pos=(230, 256, 120))
c4.relation(d, "e2", "assistant", "llm", "demande extraction,\nrédaction, guards", exit=(1, 0.2), entry=(0, 0.5),
            points=[(740, 244), (740, 110)], pos=(750, 175, 160))
c4.relation(d, "e3", "assistant", "agenda", "lit le rendez-vous lié", exit=(1, 0.5), entry=(0, 0.5),
            pos=(650, 256, 170))
c4.relation(d, "e4", "assistant", "identite", "identifie le patient", exit=(1, 0.8), entry=(0, 0.5),
            points=[(740, 316), (740, 445)], pos=(750, 352, 160))
c4.relation(d, "e5", "medecin", "assistant", "relit la synthèse\net les escalades", exit=(0.5, 0), entry=((445 - 380) / 260, 1),
            pos=(318, 380, 125))
c4.relation(d, "e6", "assistant", "cabinet", "notifie\nles red flags", exit=((635 - 380) / 260, 1), entry=(0.5, 0),
            pos=(645, 380, 90))
c4.relation(d, "e7", "patient", "urgences", "contacte, orienté par\nun message fixe si red flag",
            exit=(0.5, 1), entry=(0.5, 0), pos=(125, 380, 170))

d.text("note", 30, 590, 1020, 30,
       "L'assistant recueille et met en forme ; il ne pose aucun diagnostic. Le médecin relit, le code décide de l'escalade.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 640, largeur_case=150)
