"""Idempotent consumer, technique : version par agrégat. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotent consumer : version par agrégat", 1150, 640, name="IC version")

c4.groupe(d, "premiere", 40, 178, 1070, 120, "Première livraison : 1 et 2")
c4.groupe(d, "redelivery", 40, 313, 1070, 120, "Redelivery du même message : 3 et 4")

c4.container(d, "brk", 70, 80, "Broker", "Kafka", "livraison at-least-once", externe=True, w=220, h=80)
c4.container(d, "conso", 465, 80, 'Service catalogue', "application", 'consommateur de product.updated', w=220, h=80)
c4.base(d, "db", 860, 70, "Base du service", "PostgreSQL", 'produits, avec la dernière version appliquée', w=220, h=100)
for e in ("brk", "conso", "db"):
    c4.ligne_de_vie(d, e, 500)

c4.message(d, "m1", "conso", "brk", 230, 'poll : reçoit product.updated (produit 7, version 12)', "Kafka", n=1)
c4.message(d, "m2", "conso", "db", 275, 'met à jour si version < 12 : 1 ligne, version = 12', 'SQL', n=2)
c4.message(d, "m3", "conso", "brk", 365, 'poll : reçoit encore la version 12', "Kafka", n=3)
c4.message(d, "m4", "conso", "db", 410, 'met à jour si version < 12 : 0 ligne, ignoré', 'SQL', n=4, reponse=False)
c4.message(d, "naif", "conso", "db", 475, 'appliquer sans comparer la version', interdit=True)

d.text("note", 40, 520, 1070, 30, 'Chaque agrégat garde sa dernière version appliquée : un doublon ou un message en retard ne réécrit jamais un état plus récent.', size=14, italic=True, color="#475569")
c4.legende(d, 40, 575, largeur_case=150)
