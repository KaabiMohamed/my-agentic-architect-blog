"""Idempotent consumer, technique : contrainte métier. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotent consumer : contrainte métier", 1150, 640, name="IC contrainte métier")

c4.groupe(d, "premiere", 40, 178, 1070, 120, "Première livraison : 1 et 2")
c4.groupe(d, "redelivery", 40, 313, 1070, 120, "Redelivery du même message : 3 et 4")

c4.container(d, "brk", 70, 80, "Broker", "Kafka", "livraison at-least-once", externe=True, w=220, h=80)
c4.container(d, "conso", 465, 80, 'Service stock', "application", 'consommateur de order.paid', w=220, h=80)
c4.base(d, "db", 860, 70, "Base du service", "PostgreSQL", 'réservations, UNIQUE(order_id)', w=220, h=100)
for e in ("brk", "conso", "db"):
    c4.ligne_de_vie(d, e, 500)

c4.message(d, "m1", "conso", "brk", 230, 'poll : reçoit order.paid (commande 42)', "Kafka", n=1)
c4.message(d, "m2", "conso", "db", 275, 'insère la réservation de la commande 42', 'SQL', n=2)
c4.message(d, "m3", "conso", "brk", 365, 'poll : reçoit encore le même message', "Kafka", n=3)
c4.message(d, "m4", "conso", "db", 410, "insère encore : violation d'unicité sur order_id, ignorée", 'SQL', n=4, reponse=False)
c4.message(d, "naif", "conso", "db", 475, "insérer sans contrainte d'unicité sur order_id", interdit=True)

d.text("note", 40, 520, 1070, 30, 'La clé métier interdit le doublon : une seule réservation par commande, quel que soit le nombre de livraisons.', size=14, italic=True, color="#475569")
c4.legende(d, 40, 575, largeur_case=150)
