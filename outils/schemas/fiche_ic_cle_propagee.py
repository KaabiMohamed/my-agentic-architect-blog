"""Idempotent consumer, technique : clé propagée en aval. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotent consumer : clé propagée en aval", 1150, 640, name="IC clé propagée")

c4.groupe(d, "premiere", 40, 178, 1070, 120, "Première livraison : 1 et 2")
c4.groupe(d, "redelivery", 40, 313, 1070, 120, "Redelivery du même message : 3 et 4")

c4.container(d, "brk", 70, 80, "Broker", "Kafka", "livraison at-least-once", externe=True, w=220, h=80)
c4.container(d, "conso", 465, 80, 'Service remboursement', "application", 'consommateur de refund.requested', w=220, h=80)
c4.container(d, "db", 860, 80, "PSP", "API de paiement", "gère l'Idempotency-Key", externe=True, w=220, h=80)
for e in ("brk", "conso", "db"):
    c4.ligne_de_vie(d, e, 500)

c4.message(d, "m1", "conso", "brk", 230, 'poll : reçoit refund.requested, event_id E1', "Kafka", n=1)
c4.message(d, "m2", "conso", "db", 275, 'rembourse, Idempotency-Key: E1', 'HTTPS', n=2)
c4.message(d, "m3", "conso", "brk", 365, 'poll : reçoit encore E1', "Kafka", n=3)
c4.message(d, "m4", "conso", "db", 410, 'rembourse, même clé E1 : le PSP rejoue sa réponse', 'HTTPS', n=4, reponse=False)
c4.message(d, "naif", "conso", "db", 475, 'générer une nouvelle clé à chaque essai', interdit=True)

d.text("note", 40, 520, 1070, 30, "L'effet est externe : le consommateur ne peut pas l'annuler, il passe donc l'event_id comme idempotency key à l'API appelée.", size=14, italic=True, color="#475569")
c4.legende(d, 40, 575, largeur_case=150)
