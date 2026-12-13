"""Idempotency key : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Idempotency key", 1300, 900, name="Fiche idempotency key")

c4.groupe(d, "premier", 40, 188, 1220, 250, "Premier appel : 1 à 5")
c4.groupe(d, "rejeu", 40, 453, 1220, 170, "Rejeu après le timeout : 6 à 8")

c4.container(d, "agent", 70, 90, "Assistant", "application", "client de l'API, rejoue après un timeout",
             agent=True, w=220, h=80)
c4.container(d, "api", 390, 90, "API de réservation", "application", "applique la clé avant tout effet", w=220, h=80)
c4.base(d, "db", 710, 80, "Store des clés", "PostgreSQL", "clé, empreinte, état, réponse", w=220, h=100)
c4.container(d, "psp", 1010, 90, "PSP", "API de paiement", "débite la carte", externe=True, w=220, h=80)
for e in ("agent", "api", "db", "psp"):
    c4.ligne_de_vie(d, e, 700)

messages = [
    ("agent", "api", 248, "réserve, en-tête Idempotency-Key: K", "HTTPS", False),
    ("api", "db", 288, "enregistre K, l'empreinte de la requête, état en cours", "SQL", False),
    ("api", "psp", 328, "débite, en transmettant une clé dérivée de K", "HTTPS", False),
    ("api", "db", 368, "enregistre la réponse sous K", "SQL", False),
    ("api", "agent", 408, "renvoie 201 Created : réponse perdue, timeout", None, True),
    ("agent", "api", 513, "rejoue la même requête avec la même K", "HTTPS", False),
    ("api", "db", 553, "lit K : réponse déjà enregistrée", "SQL", True),
    ("api", "agent", 593, "renvoie la réponse enregistrée, sans nouveau débit", None, True),
]
for i, (s, t, y, label, techno, retour) in enumerate(messages):
    c4.message(d, f"m{i + 1}", s, t, y, label, techno, n=i + 1, reponse=retour)
c4.message(d, "naif", "agent", "api", 663, "rejouer avec une nouvelle clé", interdit=True)

c4.annotation(d, "risque", 40, 725, 560, 58, "✕ Une nouvelle clé à chaque essai",
              "le serveur ne reconnaît pas le rejeu : deux réservations, deux débits",
              genre="risque", legende="Ce que le pattern évite")
c4.annotation(d, "prix", 700, 725, 560, 58, "Prix : un store des clés à exploiter",
              "rétention, empreinte de la requête, requêtes concurrentes", legende="Prix à payer")
d.text("note", 40, 800, 1220, 30,
       "Après un timeout, le résultat est inconnu, pas négatif : on rejoue avec la même clé, et l'effet n'a lieu qu'une fois.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 845, largeur_case=150)
