"""Consommer, décider, publier : agent, outbox et offsets. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Agent Kafka : at-least-once sans doublon d'effet", 1220, 860,
                 name="Agent, outbox et offsets")

W, H, Y = 210, 95, 75
c4.base(d, "k", 15, Y - 10, "Kafka", "Kafka", "booking.disrupted.v1", w=W, h=H + 20, size=14)
c4.container(d, "w", 255, Y, "Agent worker", "application", "consumer", agent=True, w=W, h=H, size=14)
c4.base(d, "p", 495, Y - 10, "Postgres", "PostgreSQL", "dedup · décisions · outbox", w=W, h=H + 20, size=14)
c4.container(d, "l", 735, Y, "Model gateway, MCP", "application", "LLM · lectures", w=W, h=H, size=14)
c4.container(d, "r", 975, Y, "Relais CDC", "application", "→ rebooking.proposed.v1", w=W, h=H, size=14)
for e in ("k", "w", "p", "l", "r"):
    c4.ligne_de_vie(d, e, 650)

c4.message(d, "m1", "w", "k", 215, "poll : pnr=ABC123, eventId=E1", "Kafka", n=1)
c4.message(d, "m2", "w", "p", 265, "E1 déjà traité ?", "SQL", n=2)
c4.message(d, "m3", "p", "w", 305, "non", n=3, reponse=True)
c4.message(d, "m4", "w", "l", 355, "lit le PNR, propose (structured output)", n=4)
c4.message(d, "m5", "l", "w", 395, "options A, B", n=5, reponse=True)

c4.groupe(d, "tx", 330, 410, 300, 88, "Une seule transaction : 6")
c4.message(d, "m6", "w", "p", 480, "décision + outbox + processed(E1)", "SQL", n=6, width=2.4)

c4.message(d, "m7", "w", "k", 535, "commit offset", "Kafka", n=7)
c4.message(d, "m8", "r", "p", 582, "lit l'outbox (journal de réplication)", "CDC", n=8, reponse=True)
c4.message(d, "m9", "r", "k", 625, "publie la proposition, key = pnr", "Kafka", n=9)

c4.annotation(d, "c1", 15, 675, 560, 44, "Panne avant 6 : rejeu, le LLM est rappelé")
c4.annotation(d, "c2", 625, 675, 580, 44, "Panne entre 6 et 7 : rejeu, E1 déjà traité, on saute")

d.text("note", 15, 745, 1190, 60,
       "Le relais publie au moins une fois : l'identifiant de l'événement sortant est déterministe (E1:proposal), "
       "les consommateurs dédoublonnent dessus.\nLe LLM n'est jamais rappelé pour un événement déjà décidé : "
       "la décision enregistrée fait foi, même si un nouvel appel aurait produit un autre texte.",
       size=14, italic=True, color="#475569")
c4.legende(d, 15, 812, largeur_case=150)
