"""Transactional outbox : diagramme dynamique C4."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Transactional outbox", 1420, 790, name="Fiche outbox")

c4.frontiere(d, "svc", 30, 100, 770, 450, "Service de commande")
c4.groupe(d, "tx", 50, 128, 740, 182, "Une seule transaction : 1 et 2")
c4.container(d, "app", 70, 170, "Application de commande", "application", "change l'état d'une commande",
             w=230, h=110, size=14)
c4.base(d, "db", 530, 140, "Base de commandes", "PostgreSQL", "table métier et table outbox", w=240, h=150)
c4.container(d, "relais", 530, 410, "Relais outbox", "application", "polling SQL ou CDC ; publie jusqu'au succès, puis marque publié",
             w=240, h=115)

c4.container(d, "brk", 950, 410, "Broker", "Kafka", "journal durable", externe=True, w=230, h=115)
c4.container(d, "conso", 950, 150, "Service entrepôt", "application", "ignore un event_id déjà vu",
             externe=True, w=230, h=115)

c4.relation(d, "r1", "app", "db", "écrit le nouvel état\ndans la table métier", "SQL", n=1,
            exit=(1, 0.3), entry=(0, (203 - 140) / 150), pos=(312, 157, 215))
c4.relation(d, "r2", "app", "db", "écrit l'événement dans l'outbox,\nmême transaction", "SQL", n=2,
            exit=(1, 0.75), entry=(0, (252.5 - 140) / 150), pos=(312, 258, 215))
c4.relation(d, "r3", "relais", "db", "lit les événements\nnon publiés", "SQL ou CDC", n=3, reponse=True,
            exit=(0.5, 0), entry=(0.5, 1), pos=(430, 326, 200))
c4.relation(d, "r4", "relais", "brk", "publie\nl'événement", "Kafka", n=4,
            exit=(1, 0.5), entry=(0, 0.5), pos=(812, 420, 130))
c4.relation(d, "r5", "conso", "brk", "consomme l'événement", "Kafka", n=5,
            exit=(0.5, 1), entry=(0.5, 0), pos=(1075, 322, 220))
c4.relation(d, "naif", "app", "brk", "publier en direct après le commit", interdit=True,
            exit=(0.5, 0), entry=(1, 0.5), points=[(185, 74), (1300, 74), (1300, 467)], pos=(840, 52, 300))

c4.annotation(d, "risque", 30, 575, 560, 58, "✕ Un arrêt entre le commit et la publication",
              "perd l'événement : c'est le dual write que l'outbox supprime", genre="risque", legende="Ce que le pattern évite")
c4.annotation(d, "prix", 950, 575, 440, 58, "Prix : livraison at-least-once",
              "doublons possibles, le consommateur doit être idempotent", legende="Prix à payer")

d.text("note", 30, 655, 1360, 30,
       "L'état et l'événement sont écrits ensemble, ou pas du tout. Le relais republie jusqu'au succès : aucune perte, des doublons possibles.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 715, largeur_case=150)
