from schemas import Diagram

d = Diagram("Trois tool contracts, une seule commande", 1080, 720, name="Tool contracts checkout")

X = {"agent": 170, "mcp": 540, "client": 910}
d.box("agent", 70, 95, 200, 60, "Agent", kind="agent", sub="harness + modèle")
d.box("mcp", 440, 95, 200, 60, "MCP server", kind="outil", sub="boutique en ligne")
d.box("client", 810, 95, 200, 60, "Client", kind="humain", sub="app mobile")
for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 155), p1=(cx, 640), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


d.frame("lecture", 40, 175, 1000, 185, "Recherche et panier : réversible", kind="zone")
d.text("lecture-tech", 600, 187, 425, 20, "set_cart_item : quantité absolue, idempotent", size=12, color="#475569", align="right")
msg("m1", "agent", "mcp", 235, "1 · search_products(« chaussures trail », 42)")
msg("m2", "mcp", "agent", 270, "produits + variantId + stock", dashed=True)
msg("m3", "agent", "mcp", 305, "2 · set_cart_item(variantId, quantity: 1)")
msg("m4", "mcp", "agent", 340, "cartVersion 3 · total 89 EUR", dashed=True)

d.frame("ecriture", 40, 380, 1000, 245, "Commande : irréversible", kind="systeme")
d.text("ecriture-tech", 560, 392, 465, 20, "destructiveHint · scope orders.place · idempotency key K", size=12, color="#4338ca", align="right")
msg("m5", "agent", "mcp", 435, "3 · place_order(cartVersion 3, 89 EUR, K)")
msg("m6", "mcp", "agent", 470, "PENDING_APPROVAL", dashed=True)
msg("m7", "mcp", "client", 505, "4 · demande d'approval (push)", color="#db2777")
msg("m8", "client", "mcp", 540, "5 · approuve, hors du modèle", dashed=True, color="#db2777")
msg("m9", "agent", "mcp", 575, "6 · place_order(…, même K)", color="#4f46e5", width=2.4)
msg("m10", "mcp", "agent", 610, "CONFIRMED · orderId", dashed=True)

d.text("note", 40, 655, 1000, 50,
       "Si le panier change entre l'approval et la commande, cartVersion ne correspond plus : CART_CHANGED.\n"
       "Le client approuve toujours exactement ce qui sera commandé.",
       size=14, italic=True, color="#475569")
