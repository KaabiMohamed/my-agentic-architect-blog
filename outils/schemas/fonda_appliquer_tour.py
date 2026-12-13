"""Le domaine dispose : appliquer un tour. Diagramme dynamique C4 (composants), style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Le domaine dispose : appliquer un tour", 1400, 970, name="Appliquer un tour")

c4.frontiere(d, "graphe", 20, 60, 290, 700, "Graphe du tour", type_="Container")
c4.frontiere(d, "svc", 340, 60, 880, 700, "Service de pré-consultation", type_="Container")
c4.composant(d, "n", 50, 100, "Nœud apply_turn", "LangGraph", "nœud du graphe", w=220, h=90)
c4.composant(d, "uc", 370, 100, "Cas d'usage", "application", "couche application", w=220, h=90)
c4.composant(d, "ag", 690, 100, "Agrégat PreConsultation", "application", "domaine pur", w=240, h=90, size=14)

for e in ("n", "uc", "ag"):
    c4.ligne_de_vie(d, e, 740)

c4.message(d, "m1", "n", "uc", 240, "transmet les propositions\n+ messages du patient", n=1, decalage=-6)
c4.message(d, "m2", "uc", "ag", 290, "charge, puis applique le tour", n=2)
c4.message(d, "m3", "ag", "ag", 320, "vérifie le statut : « en cours » ?", n=3)
c4.message(d, "m4", "ag", "ag", 380, "valide chaque proposition : type, bornes,\nliste fermée, preuve → acceptations et refus motivés", n=4)
c4.message(d, "m5", "ag", "ag", 450, "enregistre les slots acceptés", n=5)
c4.message(d, "m6", "ag", "ag", 510, "applique la règle de complétion :\naucun slot obligatoire manquant ?", n=6)
c4.message(d, "m7", "ag", "ag", 580, "si oui : termine l'étape, émet step.completed,\npasse à l'étape suivante", n=7)
c4.message(d, "m8", "ag", "uc", 660, "renvoie acceptés, refus, étape terminée ?", n=8, reponse=True)
c4.message(d, "m9", "uc", "n", 710, "renvoie le résultat, agrégat enregistré", n=9, reponse=True)

c4.annotation(d, "refus", 690, 775, 530, 60, "✕ 3 : statut autre que « en cours »",
              "progression refusée : suspendue_red_flag, terminée, expirée", genre="risque")

d.text("note", 30, 850, 1360, 44,
       "Le modèle n'intervient pas ici : il a déjà proposé, et aucun champ de sa proposition ne dit « étape terminée ». "
       "La transition a une cause lisible : tous les slots obligatoires sont acceptés avec preuve.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 910, largeur_case=150)
