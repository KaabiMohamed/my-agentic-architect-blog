"""Booking saga du voyage : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Booking d'un voyage : read-only d'abord, saga ensuite", 1400, 1050,
                 name="Booking saga")

W, H = 150, 76
participants = [
    ("voyageur", "Voyageur", None),
    ("interface", "Agent interface", "application"),
    ("search", "Search", "application"),
    ("pricing", "Pricing", "application"),
    ("orch", "Orchestrator", "application"),
    ("booking", "Booking", "application"),
    ("payment", "Payment", "application"),
    ("ticketing", "Ticketing", "application"),
]
for i, (id_, nom, techno) in enumerate(participants):
    x = 30 + i * 172
    if techno is None:
        c4.personne(d, id_, x, 80, nom, w=W, h=H)
    else:
        c4.container(d, id_, x, 80, nom, techno, w=W, h=H, size=14)

c4.groupe(d, "lecture", 15, 180, 1370, 285, "Préparation en lecture seule : 1 à 5")
c4.groupe(d, "saga", 15, 535, 1370, 225, "Saga d'écritures orchestrées, chacune avec son idempotency key : 7 à 10")
c4.groupe(d, "compensation", 15, 780, 1370, 135, "Compensations : 11 si l'émission échoue, 12 si le paiement ou l'émission échoue")

for id_, _, _ in participants:
    c4.ligne_de_vie(d, id_, 930)

c4.message(d, "m1", "interface", "search", 235, "cherche les offres", n=1)
c4.message(d, "m2", "interface", "pricing", 285, "tarifie l'offre", n=2)
c4.message(d, "m3", "interface", "pricing", 335, "revalide le prix (repricing) : l'offre expire", n=3)
c4.message(d, "m4", "pricing", "interface", 385, "prix changé ou offre expirée : retour au pricing", n=4,
           reponse=True)
c4.message(d, "m5", "interface", "voyageur", 440, "demande un consentement\nexplicite, out-of-band", n=5,
           decalage=-12)
c4.message(d, "m6", "voyageur", "orch", 505, "donne son accord", n=6)
c4.message(d, "m7", "orch", "booking", 590, "réserve (idempotency key)", n=7)
c4.message(d, "m8", "orch", "payment", 640, "paie (idempotency key)", n=8)
c4.message(d, "m9", "orch", "ticketing", 690, "émet le billet", n=9)
c4.message(d, "m10", "orch", "orch", 715, "marque le voyage confirmé", n=10)
c4.message(d, "m11", "orch", "payment", 835, "rembourse (refund)", n=11)
c4.message(d, "m12", "orch", "booking", 885, "annule la réservation (cancel booking)", n=12)

d.text("note", 30, 950, 1340, 26,
       "Chaque write a son idempotency key et sa compensation : un retry ne réserve jamais deux fois.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 995, largeur_case=150)
