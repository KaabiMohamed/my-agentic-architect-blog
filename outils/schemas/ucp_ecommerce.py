from schemas import Diagram

d = Diagram("Exposer UCP sur la plateforme e-commerce : une façade devant la saga existante", 1180, 720, name="UCP e-commerce")

d.frame("ext", 30, 90, 260, 560, "Platforms (externes)", kind="zone")
d.box("p1", 60, 135, 200, 52, "Agent", kind="agent", sub="transport MCP", size=14)
d.box("p2", 60, 205, 200, 52, "App", kind="agent", sub="transport REST", size=14)
d.box("p3", 60, 275, 200, 52, "Host", kind="agent", sub="embedded checkout", size=14)
d.box("cp", 60, 420, 200, 64, "Credential provider", kind="externe", sub="émet le token", size=14)
d.box("wh", 60, 560, 200, 56, "Webhook platform", kind="externe", size=14)

d.frame("plat", 320, 90, 830, 560, "Plateforme e-commerce", kind="systeme")
d.box("fa", 360, 130, 250, 200, "Façade UCP", kind="service",
      sub="profil /.well-known/ucp\nnégociation, signatures\nidempotency store\nREST · MCP · embedded")
d.box("cat", 360, 380, 120, 64, "Catalogue", kind="service", sub="search index", size=14)
d.box("cart", 490, 380, 120, 64, "Cart", kind="service", sub="service existant", size=14)
d.box("cs", 680, 130, 220, 84, "Checkout sessions", kind="service", sub="statuts UCP, messages,\nempreinte des termes")
d.box("ui", 950, 130, 180, 84, "UI checkout", kind="humain", sub="du marchand,\nvia continue_url", size=14)
d.box("orch", 680, 380, 220, 76, "Orchestrator", kind="agent", sub="checkout saga existante")
d.box("wms", 960, 340, 170, 46, "WMS", kind="service", size=14)
d.box("psp", 960, 400, 170, 46, "PSP", kind="externe", size=14)
d.box("oms", 960, 460, 170, 46, "OMS", kind="service", size=14)
d.box("ob", 680, 556, 220, 64, "Outbox", kind="donnees", sub="événements de commande", size=14)

for i, p in enumerate(["p1", "p2", "p3"]):
    d.edge(f"in{i}", p, "fa", "UCP" if i == 1 else None, exit=(1, 0.5), entry=(0, (161 + 70 * i - 130) / 200), offset=(0, -12))
d.edge("tok", "cp", "p3", "token", exit=(0.5, 0), entry=(0.5, 1), dashed=True)
d.edge("f1", "fa", "cat", None, exit=(0.24, 1), entry=(0.5, 0))
d.edge("f2", "fa", "cart", None, exit=(0.76, 1), entry=(0.5, 0))
d.edge("f3", "fa", "cs", None, exit=(1, 0.2), entry=(0, 0.5))
d.edge("f4", "cs", "ui", None, exit=(1, 0.5), entry=(0, 0.5), dashed=True)
d.edge("f5", "cs", "orch", "complete : lance la saga\nworkflowId = id de session", exit=(0.5, 1), entry=(0.5, 0), at=0.0)
d.edge("o1", "orch", "wms", None, exit=(1, 0.3), entry=(0, 0.5))
d.edge("o2", "orch", "psp", None, exit=(1, 0.55), entry=(0, 0.5))
d.edge("o3", "orch", "oms", None, exit=(1, 0.8), entry=(0, 0.5))
d.edge("o4", "oms", "ob", "événements", exit=(0.5, 1), entry=(1, 0.5), points=[(1045, 588)], at=-0.3)
d.edge("o5", "ob", "wh", "webhooks signés (Order)", exit=(0, 0.5), entry=(1, 0.5), offset=(0, -12))

d.text("note", 30, 668, 1120, 30,
       "La façade traduit le protocole et applique ses règles ; la saga, le stock, le paiement et l'OMS ne changent pas.",
       size=14, italic=True, color="#475569")
