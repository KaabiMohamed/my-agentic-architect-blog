"""Sauvegarde d'un agrégat avec l'outbox : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Sauvegarde d'un tour avec l'outbox", 1180, 820, name="Transaction outbox")

c4.composant(d, "n", 30, 70, "Nœud du graphe", "LangGraph", "un tour", w=210, h=90)
c4.composant(d, "a", 320, 70, "Agrégat", "application", "PreConsultation, version 4", w=210, h=90)
c4.composant(d, "r", 610, 70, "Dépôt", "application", "port piloté", w=210, h=90)
c4.base(d, "pg", 910, 62, "Base de pré-consultation", "PostgreSQL", "état + outbox", w=230, h=106, size=14)

c4.groupe(d, "tx", 590, 420, 570, 210, "Une seule transaction : 5, 6 et 7")

for e in ("n", "a", "r", "pg"):
    c4.ligne_de_vie(d, e, 650)

c4.message(d, "m1", "n", "a", 210, "appelle appliquer_tour", n=1)
c4.message(d, "m2", "a", "a", 245, "enregistre step.completed,\nclé = nom de l'étape", n=2)
c4.message(d, "m3", "n", "r", 330, "sauvegarde l'agrégat", n=3)
c4.message(d, "m4", "r", "a", 380, "récupère les événements enregistrés", n=4, reponse=True)
c4.message(d, "m5", "r", "pg", 485, "écrit l'état si version = 4 → version 5", "SQL", n=5)
c4.message(d, "m6", "r", "pg", 545, "écrit les événements dans l'outbox ;\nun event_id déjà présent est ignoré", "SQL",
           n=6, decalage=-14)
c4.message(d, "m7", "r", "pg", 605, "valide la transaction (commit)", "SQL", n=7)

c4.annotation(d, "conflit", 590, 670, 570, 56, "✕ Étape 5 sans ligne touchée : conflit de version",
              "annulation : ni état, ni événement", genre="risque")

d.text("note", 30, 745, 1130, 30,
       "event_id = <type>:<pre_consultation_id>:<key>. Un nœud rejoué après une reprise réécrit le même identifiant : l'outbox le dédoublonne à l'émission.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 775, largeur_case=150)
