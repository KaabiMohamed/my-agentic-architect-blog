"""Assistant de voyage IA : diagramme de contexte C4."""
import c4

TYPE_SCHEMA = "contexte"

d = c4.diagramme("contexte", "Assistant de voyage IA", 1240, 720, name="C4 context")

c4.personne(d, "voyageur", 30, 250, "Voyageur", w=170, h=90)
c4.systeme(d, "assistant", 290, 240, "Assistant IA externe", "assistant généraliste ou agent maison",
           externe=True, w=220, h=110)
c4.systeme(d, "plateforme", 660, 230, "Plateforme de voyage\nagent-ready", "le système qu'on conçoit",
           w=250, h=130, size=16)
c4.systeme(d, "fournisseurs", 980, 70, "Suppliers", "compagnies, hôtels via GDS ou NDC (canaux de distribution aériens)",
           externe=True, w=230, h=120)
c4.systeme(d, "paiement", 980, 245, "Payment", "prestataire de paiement (PSP)", externe=True, w=230, h=100)
c4.systeme(d, "idp", 980, 410, "Identity provider", "OAuth2 / OIDC", externe=True, w=230, h=100)
c4.personne(d, "conseiller", 665, 470, "Agent humain", "reprend les edge cases", w=240, h=90)

c4.relation(d, "e1", "voyageur", "assistant", "fait une\ndemande", exit=(1, 0.5), entry=(0, 0.5), pos=(205, 250, 80))
c4.relation(d, "e2", "assistant", "plateforme", "appelle les\ncapacités", "MCP, A2A, REST",
            exit=(1, 0.5), entry=(0, 0.5), pos=(520, 236, 130))
c4.relation(d, "e3", "plateforme", "fournisseurs", "réserve\n(booking)", exit=(1, 0.2), entry=(0, 0.5),
            points=[(945, 256), (945, 130)], pos=(870, 140, 70))
c4.relation(d, "e4", "plateforme", "paiement", "paie", exit=(1, 0.5), entry=(0, 0.5), pos=(925, 270, 50))
c4.relation(d, "e5", "plateforme", "idp", "valide\nles tokens", exit=(1, 0.8), entry=(0, 0.5),
            points=[(945, 334), (945, 460)], pos=(953, 366, 75))
c4.relation(d, "e6", "plateforme", "conseiller", "escalade\nles edge cases", exit=(0.5, 1), entry=(0.5, 0),
            pos=(792, 397, 120))
c4.relation(d, "e7", "assistant", "idp", "obtient le consentement du voyageur", "OAuth2 / OIDC",
            exit=(0.5, 1), entry=(0, 0.8), points=[(400, 580), (965, 580), (965, 490)], pos=(420, 556, 400))

d.text("note", 30, 610, 1180, 26,
       "L'assistant converse et propose ; la plateforme décide, exécute et enregistre.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 660, largeur_case=150)
