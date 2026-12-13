"""Trois tool contracts, une seule commande : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Trois tool contracts, une seule commande", 1200, 890, name="Tool contracts checkout")

c4.groupe(d, "lecture", 40, 188, 1020, 200, "Recherche et panier, réversibles : 1 à 4")
c4.groupe(d, "ecriture", 40, 403, 1020, 280, "Commande, irréversible : 5 à 10")

c4.container(d, "agent", 70, 90, "Agent", "application", "harness + modèle", agent=True, w=220, h=80)
c4.container(d, "mcp", 440, 90, "MCP server", "application", "boutique en ligne", w=220, h=80)
c4.personne(d, "client", 810, 90, "Client", "app mobile", w=220, h=80)
for e in ("agent", "mcp", "client"):
    c4.ligne_de_vie(d, e, 700)

messages = [
    ("agent", "mcp", 248, "appelle search_products(« chaussures trail », 42)", "MCP", False),
    ("mcp", "agent", 288, "renvoie produits + variantId + stock", None, True),
    ("agent", "mcp", 328, "appelle set_cart_item(variantId, quantity: 1)", "MCP", False),
    ("mcp", "agent", 368, "renvoie cartVersion 3 · total 89 EUR", None, True),
    ("agent", "mcp", 463, "appelle place_order(cartVersion 3, 89 EUR, K)", "MCP", False),
    ("mcp", "agent", 503, "renvoie PENDING_APPROVAL", None, True),
    ("mcp", "client", 543, "envoie une demande d'approval", "push", False),
    ("client", "mcp", 583, "approuve, hors du modèle", None, True),
    ("agent", "mcp", 623, "rappelle place_order(…, même K)", "MCP", False),
    ("mcp", "agent", 663, "renvoie CONFIRMED · orderId", None, True),
]
for i, (s, t, y, label, techno, retour) in enumerate(messages):
    c4.message(d, f"m{i + 1}", s, t, y, label, techno, n=i + 1, reponse=retour)

c4.annotation(d, "contrat-lecture", 40, 715, 300, 60, "Contrat de set_cart_item (3)", "quantité absolue, idempotent")
c4.annotation(d, "contrat-ecriture", 355, 715, 360, 60, "Contrat de 5 à 10", "destructiveHint · scope orders.place · idempotency key K")
c4.annotation(d, "risque", 730, 715, 330, 60, "✕ Un panier modifié après l'approval",
              "cartVersion ne correspond plus : CART_CHANGED", genre="risque")
d.text("note", 40, 790, 1020, 30,
       "Le client approuve toujours exactement ce qui sera commandé.",
       size=14, italic=True, color="#475569")
c4.libelle_legende(d, "note", "Contrat de l'outil")
c4.legende(d, 40, 835, largeur_case=148)
