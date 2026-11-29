from schemas import Diagram

d = Diagram("Checkout : panier réversible d'abord, saga ensuite", 1080, 660, name="Checkout saga")

ROUGE = "#dc2626"

d.frame("lecture", 40, 80, 1000, 150, "Préparation : réversible", kind="zone")
d.box("search", 60, 135, 200, 64, "Search", kind="service")
d.box("cart", 310, 135, 200, 64, "Cart", kind="service", sub="set_cart_item, idempotent")
d.box("review", 560, 135, 200, 64, "Review cart", kind="service", sub="cartVersion figée")
d.box("consent", 810, 135, 200, 64, "Customer consent", kind="humain", sub="explicite, out-of-band")
d.edge("l1", "search", "cart", exit=(1, 0.5), entry=(0, 0.5))
d.edge("l2", "cart", "review", exit=(1, 0.5), entry=(0, 0.5))
d.edge("l3", "review", "consent", exit=(1, 0.5), entry=(0, 0.5))
d.edge("boucle", "review", "cart", "panier modifié : nouvelle version", exit=(0.5, 0), entry=(0.5, 0),
       points=[(660, 113), (410, 113)], dashed=True)

d.frame("saga", 40, 280, 1000, 320, "Saga : write operations, orchestrées", kind="systeme")
d.box("stock", 60, 335, 200, 64, "Reserve stock", kind="agent", sub="workflowId = idempotency key")
d.box("auth", 310, 335, 200, 64, "Authorize payment", kind="agent", sub="pas de capture")
d.box("order", 560, 335, 200, 64, "Create order", kind="agent", sub="OMS")
d.box("ok", 810, 335, 200, 64, "Commande confirmée", kind="outil", sub="capture à l'expédition")
d.edge("go", "consent", "stock", "accord", exit=(0.5, 1), entry=(0.5, 0), points=[(910, 255), (160, 255)], at=0.0)
d.edge("s1", "stock", "auth", exit=(1, 0.5), entry=(0, 0.5))
d.edge("s2", "auth", "order", exit=(1, 0.5), entry=(0, 0.5))
d.edge("s3", "order", "ok", exit=(1, 0.5), entry=(0, 0.5))

d.box("release", 60, 505, 200, 64, "Release stock", kind="risque", size=14)
d.box("void", 310, 505, 200, 64, "Void authorization", kind="risque", size=14)
d.edge("c1", "auth", "release", "payment declined", exit=(0.5, 1), entry=(0.5, 0), points=[(410, 452), (160, 452)],
       dashed=True, color=ROUGE, at=0.05)
d.edge("c2", "order", "void", "order failed", exit=(0.5, 1), entry=(1, 0.5), points=[(660, 537)],
       dashed=True, color=ROUGE, at=-0.2)
d.edge("c3", "void", "release", None, exit=(0, 0.5), entry=(1, 0.5), dashed=True, color=ROUGE)

d.text("note", 40, 620, 1000, 30,
       "Autoriser n'est pas encaisser : la capture a lieu à l'expédition, une autorisation se libère sans frais.",
       size=14, italic=True, color="#475569")
