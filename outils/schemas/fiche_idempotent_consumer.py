"""Idempotent consumer : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotent consumer", 1300, 930, name="Fiche idempotent consumer")

c4.groupe(d, "premiere", 40, 188, 1220, 225, "Première livraison : 1 à 4")
c4.groupe(d, "tx", 470, 255, 770, 95, "Une seule transaction : 2 et 3")
c4.groupe(d, "redelivery", 40, 428, 1220, 225, "Redelivery du même message : 5 à 8")

c4.container(d, "brk", 70, 90, "Broker", "Kafka", "livraison at-least-once", externe=True, w=220, h=80)
c4.container(d, "conso", 520, 90, "Service stock", "application", "consommateur de order.paid", w=220, h=80)
c4.base(d, "db", 970, 80, "Base du service", "PostgreSQL", "table métier et processed_messages", w=240, h=100)
for e in ("brk", "conso", "db"):
    c4.ligne_de_vie(d, e, 730)

c4.message(d, "m1", "conso", "brk", 240, "poll : reçoit order.paid, event_id E1", "Kafka", n=1)
c4.message(d, "m2", "conso", "db", 300, "insère E1 dans processed_messages", "SQL", n=2)
c4.message(d, "m3", "conso", "db", 335, "réserve le stock de la commande", "SQL", n=3)
c4.message(d, "m4", "conso", "conso", 368, "s'arrête avant de commiter l'offset", n=4)
c4.message(d, "m5", "conso", "brk", 485, "poll : reçoit encore E1", "Kafka", n=5)
c4.message(d, "m6", "conso", "db", 515, "insère E1 : conflit de clé, déjà traité", "SQL", n=6)
c4.message(d, "m7", "conso", "db", 560, "annule la transaction, aucun effet", "SQL", n=7)
c4.message(d, "m8", "conso", "brk", 615, "commite l'offset", "Kafka", n=8)
c4.message(d, "naif", "conso", "db", 695, "appliquer l'effet sans enregistrer E1", interdit=True)

c4.annotation(d, "risque", 40, 755, 560, 58, "✕ Sans trace des messages traités",
              "la redelivery réserve le stock une seconde fois",
              genre="risque", legende="Ce que le pattern évite")
c4.annotation(d, "prix", 700, 755, 560, 58, "Prix : une table qui grossit",
              "rétention à fixer ; un event_id stable exigé du producteur", legende="Prix à payer")
d.text("note", 40, 830, 1220, 30,
       "Le message peut arriver deux fois ; l'effet, une seule. La trace et l'effet sont écrits dans la même transaction.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 875, largeur_case=150)
