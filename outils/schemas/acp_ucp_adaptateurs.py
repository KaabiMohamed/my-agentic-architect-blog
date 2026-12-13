"""ACP et UCP : deux adaptateurs fins devant un même cœur de checkout, diagramme de composants C4 (hexagonal)."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "Checkout : deux adaptateurs fins, un même cœur", 1400, 730, name="ACP et UCP")

c4.systeme(d, "agent_acp", 20, 170, "Agent ACP", externe=True, w=160, h=80)
c4.systeme(d, "agent_ucp", 20, 420, "Agent UCP", externe=True, w=160, h=80)

c4.frontiere(d, "plateforme", 240, 80, 940, 490, "Plateforme e-commerce : merchant of record")
c4.frontiere(d, "checkout", 260, 115, 600, 430, "Checkout", type_="Container")

c4.composant(d, "ad_acp", 330, 150, "Adaptateur ACP", "application",
             "statuts et messages ACP, token délégué, webhooks signés", w=220, h=120)
c4.composant(d, "ad_ucp", 330, 400, "Adaptateur UCP", "application",
             "statuts UCP, continue_url, handlers et mandats, signatures HTTP", w=220, h=120)
c4.composant(d, "coeur", 640, 150, "Cœur de checkout", "application",
             "session et cartVersion ; totaux autoritatifs ; idempotency store ; règles d'approval ; port Paiement",
             w=200, h=370, size=16)

c4.container(d, "wms", 950, 130, "WMS", "application", "stock (Warehouse Management System)", w=210, h=95)
c4.container(d, "orch", 950, 290, "Orchestrator", "application", "checkout saga", w=210, h=90)
c4.container(d, "oms", 950, 450, "OMS", "application", "commandes (Order Management System)", w=210, h=95)
c4.systeme(d, "psp", 1210, 470, "PSP du marchand", externe=True, w=175, h=80, size=14)

c4.relation(d, "e1", "agent_acp", "ad_acp", "appelle", "ACP : REST\nou MCP", exit=(1, 0.5), entry=(0, 0.5),
            pos=(186, 166, 140))
c4.relation(d, "e2", "agent_ucp", "ad_ucp", "appelle", "UCP : REST,\nMCP ou A2A", exit=(1, 0.5), entry=(0, 0.5),
            pos=(186, 400, 140))
c4.relation(d, "e3", "ad_acp", "coeur", "appelle le\nport Checkout", exit=(1, 0.5), entry=(0, 60 / 370),
            pos=(555, 168, 90))
c4.relation(d, "e4", "ad_ucp", "coeur", "appelle le\nport Checkout", exit=(1, 0.5), entry=(0, 310 / 370),
            pos=(555, 418, 90))
c4.relation(d, "e5", "coeur", "orch", "lance la\ncheckout saga", exit=(1, 185 / 370), entry=(0, 0.5),
            pos=(862, 293, 90))
c4.relation(d, "s1", "orch", "wms", "réserve le stock", exit=(0.5, 0), entry=(0.5, 1), pos=(1062, 238, 110))
c4.relation(d, "s2", "orch", "oms", "crée la\ncommande", exit=(0.5, 1), entry=(0.5, 0), pos=(1062, 392, 110))
c4.relation(d, "s3", "orch", "psp", "autorise\nle paiement", exit=(1, 0.5), entry=(0.5, 0), points=[(1297.5, 335)],
            pos=(1304, 380, 95))

d.text("note", 20, 590, 1360, 44,
       "Les adaptateurs traduisent les formats, les statuts et les signatures ; ils ne portent aucune règle métier.\n"
       "Le cœur décide une seule fois : prix, stock, idempotence, approval. Les événements de commande partent de l'outbox vers chaque adaptateur.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 665, largeur_case=170)
