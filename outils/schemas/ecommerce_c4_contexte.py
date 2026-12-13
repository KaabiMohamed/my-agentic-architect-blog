"""Assistant e-commerce IA : diagramme de contexte C4."""
import c4

TYPE_SCHEMA = "contexte"

d = c4.diagramme("contexte", "Plateforme e-commerce agent-ready", 1350, 720, name="C4 context e-commerce")

c4.personne(d, "client", 30, 255, "Client", "exprime le besoin, approuve la commande", w=190, h=100)
c4.systeme(d, "assistant", 330, 250, "Assistant IA externe", "assistant généraliste ou agent maison",
           externe=True, w=230, h=110)
c4.systeme(d, "plateforme", 690, 230, "Plateforme e-commerce\nagent-ready",
           "le système qu'on conçoit : décide, exécute, enregistre", w=280, h=150, size=16)
c4.systeme(d, "vendeurs", 1100, 80, "Vendeurs", "marques, marketplace ; catalogue et stock", externe=True, w=220, h=100)
c4.systeme(d, "psp", 1100, 255, "Payment (PSP)", "autorise et capture les paiements", externe=True, w=220, h=100)
c4.systeme(d, "transport", 1100, 440, "Carriers", "livraison, suivi, retours", externe=True, w=220, h=100)
c4.systeme(d, "idp", 330, 470, "Identity provider", "authentifie le client, recueille son consentement",
           externe=True, w=230, h=110)
c4.personne(d, "support", 715, 480, "Service client", "reprend les edge cases", w=230, h=90)

c4.relation(d, "e1", "client", "assistant", "demande", exit=(1, 0.5), entry=(0, 0.5), pos=(228, 278, 95))
c4.relation(d, "e2", "assistant", "plateforme", "appelle les outils\n", "MCP, A2A, REST",
            exit=(1, 0.5), entry=(0, 0.5), pos=(568, 262, 118))
c4.relation(d, "e3", "plateforme", "vendeurs", "lit le catalogue\net le stock", exit=(1, 0.2), entry=(0, 0.5),
            points=[(1040, 260), (1040, 130)], pos=(1048, 170, 110))
c4.relation(d, "e4", "plateforme", "psp", "fait payer", exit=(1, 0.5), entry=(0, 0.5), pos=(990, 286, 90))
c4.relation(d, "e5", "plateforme", "transport", "fait expédier", exit=(1, 0.8), entry=(0, 0.5),
            points=[(1040, 350), (1040, 490)], pos=(1048, 400, 100))
c4.relation(d, "e6", "plateforme", "support", "escalade\nles cas limites", exit=(0.5, 1), entry=(0.5, 0),
            pos=(838, 410, 120))
c4.relation(d, "e7", "assistant", "idp", "demande le consentement\ndu client", "OAuth2 / OIDC",
            exit=(0.5, 1), entry=(0.5, 0), pos=(452, 382, 200))

d.text("note", 30, 600, 1260, 30,
       "L'assistant converse et propose ; la plateforme décide, exécute et enregistre.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 655)
