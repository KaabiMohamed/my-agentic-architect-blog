"""Idempotent consumer, technique : effet naturellement idempotent. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotent consumer : effet naturellement idempotent", 1150, 640, name="IC effet absolu")

c4.groupe(d, "premiere", 40, 178, 1070, 120, "Première livraison : 1 et 2")
c4.groupe(d, "redelivery", 40, 313, 1070, 120, "Redelivery du même message : 3 et 4")

c4.container(d, "brk", 70, 80, "Broker", "Kafka", "livraison at-least-once", externe=True, w=220, h=80)
c4.container(d, "conso", 465, 80, 'Service commande', "application", 'consommateur de order.paid', w=220, h=80)
c4.base(d, "db", 860, 70, "Base du service", "PostgreSQL", 'table des commandes', w=220, h=100)
for e in ("brk", "conso", "db"):
    c4.ligne_de_vie(d, e, 500)

c4.message(d, "m1", "conso", "brk", 230, 'poll : reçoit order.paid (commande 42, PAID)', "Kafka", n=1)
c4.message(d, "m2", "conso", "db", 275, 'écrit status = PAID pour la commande 42', 'SQL', n=2)
c4.message(d, "m3", "conso", "brk", 365, 'poll : reçoit encore le même message', "Kafka", n=3)
c4.message(d, "m4", "conso", "db", 410, 'réécrit status = PAID : même état, rien ne change', 'SQL', n=4, reponse=False)
c4.message(d, "naif", "conso", "db", 475, 'appliquer un delta : stock = stock - 1', interdit=True)

d.text("note", 40, 520, 1070, 30, "Le message porte l'état cible, pas une variation : l'appliquer deux fois donne le même résultat, sans aucune trace à garder.", size=14, italic=True, color="#475569")
c4.legende(d, 40, 575, largeur_case=150)
