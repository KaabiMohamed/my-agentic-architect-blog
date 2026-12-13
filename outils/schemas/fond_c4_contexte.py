"""Plateforme de voyage : diagramme de contexte C4 (niveau 1)."""
import c4

TYPE_SCHEMA = "contexte"

d = c4.diagramme("contexte", "Plateforme de voyage", 1160, 720, name="C4 contexte")

c4.personne(d, "v", 40, 100, "Voyageur", w=220, h=80)
c4.systeme(d, "a", 40, 320, "Assistant IA externe", externe=True, w=220, h=80, size=14)
c4.systeme(d, "iam", 40, 500, "Identity provider", externe=True, w=220, h=80, size=14)
c4.systeme(d, "p", 450, 210, "Plateforme de voyage", "recherche, tarifie et réserve des voyages",
           w=260, h=120, size=17)
c4.systeme(d, "g", 900, 100, "GDS et compagnies", "inventaire et tarifs", externe=True, w=220, h=100, size=14)
c4.systeme(d, "pay", 900, 360, "Prestataire de paiement", externe=True, w=220, h=80, size=14)

c4.relation(d, "va", "v", "a", "discute avec", exit=(0.5, 1), entry=(0.5, 0), pos=(160, 250, 120))
c4.relation(d, "vp", "v", "p", "réserve en direct sur", exit=(1, 0.5), entry=(0, 0.2), pos=(300, 118, 170))
c4.relation(d, "ap", "a", "p", "recherche et réserve\nvia MCP", exit=(1, 0.5), entry=(0, 0.75),
            pos=(300, 362, 150))
c4.relation(d, "pg", "p", "g", "interroge les offres\nvia NDC ou EDIFACT", exit=(1, 0.25), entry=(0, 0.5),
            pos=(775, 222, 160))
c4.relation(d, "ppay", "p", "pay", "encaisse via", exit=(1, 0.75), entry=(0, 0.5), pos=(805, 318, 100))
c4.relation(d, "aiam", "a", "iam", "obtient un token\ndélégué de", exit=(0.5, 1), entry=(0.5, 0),
            pos=(160, 430, 140))

d.text("note", 40, 610, 1080, 24,
       "Aucune technologie à ce niveau : le système, ses utilisateurs, ses systèmes externes.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 660, largeur_case=160)
