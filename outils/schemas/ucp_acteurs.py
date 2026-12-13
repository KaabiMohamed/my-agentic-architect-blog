"""UCP : découverte, négociation, paiement, diagramme dynamique C4 en style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "UCP : découverte, négociation, paiement", 1300, 900, name="UCP acteurs")

c4.groupe(d, "decouverte", 20, 205, 1260, 290, "Découverte et négociation : 1 à 6")
c4.groupe(d, "paiement", 20, 510, 1260, 270, "Paiement : 7 à 11")

c4.systeme(d, "cp", 40, 100, "Credential provider", "wallet, tokenisation", externe=True, w=220, h=80)
c4.systeme(d, "pf", 340, 100, "Platform", "agent, app, super app", w=220, h=80)
c4.systeme(d, "bz", 700, 100, "Business", "merchant of record", w=220, h=80)
c4.systeme(d, "psp", 1040, 100, "PSP", "autorise, débite", externe=True, w=220, h=80)
for e in ("cp", "pf", "bz", "psp"):
    c4.ligne_de_vie(d, e, 790)

c4.message(d, "m1", "pf", "bz", 255, "lit /.well-known/ucp (mis en cache)", "HTTPS", n=1)
c4.message(d, "m2", "bz", "pf", 295, "services, capabilities, payment handlers, keys", n=2, reponse=True)
c4.message(d, "m3", "pf", "bz", 335, "create checkout + UCP-Agent (URL du profil)", "UCP", n=3)
c4.message(d, "m4", "bz", "pf", 375, "récupère le profil platform", "HTTPS", n=4)
c4.message(d, "m5", "bz", "bz", 400, "calcule l'intersection :\nnom, version, extensions", n=5)
c4.message(d, "m6", "bz", "pf", 465, "checkout + capabilities actives", n=6, reponse=True)
c4.message(d, "m7", "pf", "cp", 560, "exécute le handler", n=7)
c4.message(d, "m8", "cp", "pf", 600, "token opaque", n=8, reponse=True)
c4.message(d, "m9", "pf", "bz", 640, "complete checkout (token ou mandat)", "UCP", n=9)
c4.message(d, "m10", "bz", "psp", 690, "débite", n=10)
c4.message(d, "m11", "bz", "pf", 740, "completed + order", n=11, reponse=True)

d.text("note", 20, 805, 1260, 30,
       "Le business choisit les capabilities actives (server-selects) ; le token va du credential provider au PSP sans que la platform voie la carte.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 850, largeur_case=170)
