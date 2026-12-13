"""Exposer UCP sur la plateforme e-commerce : une façade devant la saga existante, diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Plateforme e-commerce : façade UCP devant la saga existante", 1400, 900,
                 name="UCP e-commerce")

c4.groupe(d, "ext", 20, 85, 230, 675, "Platforms (externes)")
c4.systeme(d, "p1", 40, 120, "Agent", "platform", externe=True, w=190, h=70, size=14)
c4.systeme(d, "p2", 40, 210, "App", "platform", externe=True, w=190, h=70, size=14)
c4.systeme(d, "p3", 40, 300, "Host", "platform, embedded checkout", externe=True, w=190, h=70, size=14)
c4.systeme(d, "cp", 40, 455, "Credential provider", "émet le token", externe=True, w=190, h=80, size=14)
c4.systeme(d, "wh", 40, 660, "Webhook platform", externe=True, w=190, h=70, size=14)

c4.frontiere(d, "plat", 330, 85, 895, 685, "Plateforme e-commerce")
c4.container(d, "fa", 370, 120, "Façade UCP", "application",
             "profil /.well-known/ucp, négociation, signatures, idempotency store ; REST · MCP · embedded",
             w=260, h=250)
c4.container(d, "cat", 760, 110, "Catalogue", "application", "search index", w=190, h=85, size=14)
c4.container(d, "cart", 760, 215, "Cart", "application", "service existant", w=190, h=85, size=14)
c4.container(d, "cs", 760, 330, "Checkout sessions", "application", "statuts UCP, messages, empreinte des termes",
             w=190, h=110, size=14)
c4.container(d, "ui", 1035, 330, "UI checkout", "application", "du marchand, via continue_url", w=170, h=110, size=14)
c4.container(d, "orch", 760, 500, "Orchestrator", "application", "checkout saga existante", w=190, h=95, size=14)
c4.container(d, "wms", 1035, 475, "WMS", "application", "stock", w=170, h=80, size=14)
c4.container(d, "oms", 760, 650, "OMS", "application", "commandes", w=190, h=90, size=14)
c4.base(d, "ob", 420, 640, "Outbox", "application", "événements de commande", w=210, h=110, size=14)
c4.systeme(d, "psp", 1243, 541, "PSP", "paiement", externe=True, w=152, h=80, size=14)

for i, (p, techno) in enumerate((("p1", "UCP : MCP"), ("p2", "UCP : REST"), ("p3", "UCP : embedded"))):
    y = 155 + 90 * i
    c4.relation(d, f"in{i}", p, "fa", "appelle\n", techno, exit=(1, 0.5), entry=(0, (y - 120) / 250),
                pos=(236, y - 42, 100))
c4.relation(d, "tok", "p3", "cp", "obtient le token", exit=(0.5, 1), entry=(0.5, 0), pos=(142, 402, 105))
c4.relation(d, "f1", "fa", "cat", "cherche\nles produits", exit=(1, (152.5 - 120) / 250), entry=(0, 0.5),
            pos=(640, 114, 115))
c4.relation(d, "f2", "fa", "cart", "gère le panier", exit=(1, (257.5 - 120) / 250), entry=(0, 0.5),
            pos=(640, 236, 115))
c4.relation(d, "f3", "fa", "cs", "crée et met à jour\nles sessions", exit=(1, (355 - 120) / 250),
            entry=(0, 25 / 110), pos=(638, 317, 120))
c4.relation(d, "f4", "cs", "ui", "ouvre via\ncontinue_url", reponse=True, exit=(1, 0.5), entry=(0, 0.5),
            pos=(956, 345, 80))
c4.relation(d, "f5", "cs", "orch", "complete : lance la saga\nworkflowId = id de session", exit=(0.5, 1),
            entry=(0.5, 0), pos=(862, 450, 170))
c4.relation(d, "o1", "orch", "wms", "réserve\nle stock", exit=(1, 15 / 95), entry=(0, 0.5), pos=(958, 518, 75))
c4.relation(d, "o2", "orch", "psp", "autorise le paiement", exit=(1, 81 / 95), entry=(0, 0.5), pos=(1000, 586, 200))
c4.relation(d, "o3", "orch", "oms", "crée la commande", exit=(0.5, 1), entry=(0.5, 0), pos=(862, 612, 120))
c4.relation(d, "o4", "oms", "ob", "écrit les\névénements", exit=(0, 0.5), entry=(1, 55 / 110), pos=(640, 650, 110))
c4.relation(d, "o5", "fa", "ob", "lit les\névénements", reponse=True, exit=(0.6, 1), entry=(0.6 * 260 / 210 - 50 / 210, 0),
            pos=(534, 520, 90))
c4.relation(d, "o6", "fa", "wh", "envoie les webhooks\nsignés (Order)", exit=(0.08, 1), entry=(1, 0.5),
            points=[(390.8, 695)], pos=(236, 650, 150))

d.text("note", 20, 790, 1360, 30,
       "La façade traduit le protocole et applique ses règles ; la saga, le stock, le paiement et l'OMS ne changent pas.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 840, largeur_case=160)
