"""Plateforme de voyage : réservation par un agent, diagramme dynamique C4 en style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Réservation par un agent", 1260, 780, name="C4 dynamique")

c4.systeme(d, "a", 30, 80, "Assistant IA", externe=True, w=200, h=80, size=15)
c4.container(d, "gw", 280, 80, "API gateway", "Kong", w=200, h=80, size=15)
c4.container(d, "m", 530, 80, "MCP server", "Spring AI", w=200, h=80, size=15)
c4.container(d, "p", 780, 80, "Tarification", "Spring Boot", w=200, h=80, size=15)
c4.container(d, "b", 1030, 80, "Réservation", "Spring Boot", w=200, h=80, size=15)
for e in ("a", "gw", "m", "p", "b"):
    c4.ligne_de_vie(d, e, 640)

c4.message(d, "m1", "a", "gw", 225, "appelle le tool reserver(offreId)\navec le token délégué\n", "MCP / HTTPS",
           n=1, decalage=-16)
c4.message(d, "m2", "gw", "m", 275, "transmet : token validé,\nquotas OK", "MCP / HTTPS", n=2, decalage=-8)
c4.message(d, "m3", "m", "p", 325, "demande si le prix est toujours valable", "REST", n=3)
c4.message(d, "m4", "p", "m", 370, "confirme : valable 15 min", n=4, reponse=True)
c4.message(d, "m5", "m", "a", 415, "demande la confirmation : récapitulatif", n=5, reponse=True)
c4.message(d, "m6", "a", "m", 460, "transmet la confirmation du voyageur", "MCP / HTTPS", n=6)
c4.message(d, "m7", "m", "b", 505, "crée la réservation", "REST", n=7)
c4.message(d, "m8", "b", "m", 550, "renvoie le PNR créé", n=8, reponse=True)
c4.message(d, "m9", "m", "a", 595, "renvoie la référence de réservation", n=9, reponse=True)

d.text("note", 30, 665, 1200, 24,
       "Le prix est revalidé avant la confirmation du voyageur ; la réservation n'est créée qu'après.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 715, largeur_case=160)
