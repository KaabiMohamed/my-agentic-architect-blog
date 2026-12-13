"""Checkout saga e-commerce : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Checkout : panier réversible d'abord, saga ensuite", 1400, 1050,
                 name="Checkout saga")

c4.groupe(d, "prep", 20, 168, 1360, 240, "Préparation, réversible : 1 à 4")
c4.groupe(d, "saga", 20, 423, 1360, 272, "Saga orchestrée, write operations : 5 à 9")
c4.groupe(d, "comp", 20, 710, 1360, 150, "Compensations en cas d'échec : 10 et 11")

participants = [
    ("client", 105), ("assistant", 300), ("interface", 495), ("orch", 690),
    ("wms", 885), ("psp", 1080), ("oms", 1275),
]
X = dict(participants)
W, H = 170, 82
c4.personne(d, "client", X["client"] - W / 2, 70, "Client", w=W, h=H)
c4.systeme(d, "assistant", X["assistant"] - W / 2, 70, "Assistant IA externe", externe=True, w=W, h=H, size=14)
c4.container(d, "interface", X["interface"] - W / 2, 70, "Agent interface", "application", "MCP server",
             w=W, h=H, size=14)
c4.container(d, "orch", X["orch"] - W / 2, 70, "Orchestrator", "application", "durable workflow", w=W, h=H, size=14)
c4.container(d, "wms", X["wms"] - W / 2, 70, "WMS", "application", "stock", w=W, h=H, size=14)
c4.systeme(d, "psp", X["psp"] - W / 2, 70, "PSP", "paiement", externe=True, w=W, h=H, size=14)
c4.container(d, "oms", X["oms"] - W / 2, 70, "OMS", "application", "commandes", w=W, h=H, size=14)
for e, _ in participants:
    c4.ligne_de_vie(d, e, 870)

c4.message(d, "m1", "assistant", "interface", 225, "recherche : search_products", "MCP", n=1)
c4.message(d, "m2", "assistant", "interface", 280, "remplit le panier :\nset_cart_item, idempotent", "MCP", n=2, decalage=-16)
c4.message(d, "m3", "assistant", "interface", 345, "relit le panier :\ncartVersion figée", "MCP", n=3,
           reponse=True, decalage=-16)
c4.message(d, "m4", "client", "interface", 395, "donne son accord explicite sur la cartVersion, out-of-band", n=4)

c4.message(d, "m5", "interface", "orch", 490, "lance la saga\nworkflowId = idempotency key", n=5, decalage=-16)
c4.message(d, "m6", "orch", "wms", 535, "réserve le stock", n=6)
c4.message(d, "m7", "orch", "psp", 580, "autorise le paiement, pas de capture", n=7)
c4.message(d, "m8", "orch", "oms", 625, "crée la commande", n=8)
c4.message(d, "m9", "orch", "interface", 670, "confirme la commande", n=9, reponse=True)

c4.message(d, "m10", "orch", "psp", 780, "si 8 échoue (order failed) :\nannule l'autorisation (void authorization)", n=10, decalage=-16)
c4.message(d, "m11", "orch", "wms", 840, "si 7 ou 8 échoue :\nlibère le stock (release stock)", n=11, decalage=-16)

c4.annotation(d, "boucle", 20, 885, 640, 58, "Panier modifié entre 3 et 4 : nouvelle cartVersion",
              "on revient à la revue du panier (3) avant tout accord")
c4.annotation(d, "capture", 740, 885, 640, 58, "Commande confirmée : capture à l'expédition",
              "l'autorisation se libère sans frais si la saga échoue")

d.text("note", 20, 958, 1360, 30,
       "Autoriser n'est pas encaisser : la capture a lieu à l'expédition, une autorisation se libère sans frais.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 1000, largeur_case=150)
