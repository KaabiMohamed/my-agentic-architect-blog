"""Extraction puis rédaction : un tour en deux appels. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Extraction puis rédaction : un tour en deux appels", 1400, 860,
                 name="Extraction puis rédaction")

c4.container(d, "g", 60, 70, "Graphe du tour", "LangGraph", "orchestration", w=220, h=90)
c4.container(d, "m", 380, 70, "Modèle · extraction", "LLM", "prompt court, température 0", agent=True, w=230, h=90)
c4.container(d, "dom", 710, 70, "Domaine", "application", "agrégat PreConsultation", w=220, h=90)
c4.container(d, "red", 1030, 70, "Modèle · rédaction", "LLM", "prompt d'étape", agent=True, w=230, h=90)

c4.groupe(d, "f1", 20, 180, 1360, 150, "Extraction, sautée si aucun slot manquant : 1 et 2")
c4.groupe(d, "f2", 20, 345, 1360, 130, "Validation par le code : 3 et 4")
c4.groupe(d, "f3", 20, 490, 1360, 130, "Rédaction : 5 et 6")

for e in ("g", "m", "dom", "red"):
    c4.ligne_de_vie(d, e, 625)

c4.message(d, "m1", "g", "m", 245, "envoie les messages du patient\n+ les slots de l'étape", n=1, decalage=-8)
c4.message(d, "m2", "m", "g", 300, "propose des faits, avec preuves", n=2, reponse=True)
c4.message(d, "m3", "g", "dom", 405, "applique les propositions", n=3)
c4.message(d, "m4", "dom", "g", 450, "renvoie slots acceptés + refus motivés", n=4, reponse=True)
c4.message(d, "m5", "g", "red", 550, "envoie contexte d'étape + slots acceptés + refus", n=5)
c4.message(d, "m6", "red", "g", 595, "rédige la réponse au patient", n=6, reponse=True)

c4.annotation(d, "p1", 30, 650, 640, 70, "Extraction en panne : le tour continue",
              "aucun slot ce tour-là ; la réponse part quand même et redemandera au tour suivant")
c4.annotation(d, "p2", 720, 650, 660, 70, "✕ Rédaction en panne : réponse de repli fixe",
              "rien à afficher sans elle ; le graphe envoie un message fixe, non généré", genre="risque")

d.text("note", 30, 740, 1360, 24,
       "Deux appels de modèle, une décision du domaine entre les deux, deux pannes qui n'ont pas le même coût.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 790, largeur_case=150)
