"""Trois tool contracts, une seule réservation : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Trois tool contracts, une seule réservation", 1200, 890, name="Tool contracts booking")

c4.groupe(d, "lecture", 40, 188, 1020, 200, "Lecture seule : 1 à 4")
c4.groupe(d, "ecriture", 40, 403, 1020, 280, "Écriture engageante : 5 à 10")

c4.container(d, "agent", 70, 90, "Agent", "application", "harness + modèle", agent=True, w=220, h=80)
c4.container(d, "mcp", 440, 90, "MCP server", "application", "plateforme de voyage", w=220, h=80)
c4.personne(d, "voyageur", 810, 90, "Voyageur", "app mobile", w=220, h=80)
for e in ("agent", "mcp", "voyageur"):
    c4.ligne_de_vie(d, e, 700)

messages = [
    ("agent", "mcp", 248, "appelle search_offers(CDG, JFK, 2026-12-18)", "MCP", False),
    ("mcp", "agent", 288, "renvoie offres + offerId + expiresAt", None, True),
    ("agent", "mcp", 328, "appelle reprice_offer(offerId)", "MCP", False),
    ("mcp", "agent", 368, "renvoie CONFIRMED · 612 EUR", None, True),
    ("agent", "mcp", 463, "appelle create_booking(offerId, 612 EUR, K)", "MCP", False),
    ("mcp", "agent", 503, "renvoie PENDING_APPROVAL", None, True),
    ("mcp", "voyageur", 543, "envoie une demande d'approval", "push, CIBA", False),
    ("voyageur", "mcp", 583, "approuve, hors du modèle", None, True),
    ("agent", "mcp", 623, "rappelle create_booking(…, même K)", "MCP", False),
    ("mcp", "agent", 663, "renvoie CONFIRMED · PNR", None, True),
]
for i, (s, t, y, label, techno, retour) in enumerate(messages):
    c4.message(d, f"m{i + 1}", s, t, y, label, techno, n=i + 1, reponse=retour)

c4.annotation(d, "contrat-lecture", 40, 715, 300, 60, "Contrat de 1 à 4", "readOnlyHint · scope trips.read")
c4.annotation(d, "contrat-ecriture", 355, 715, 360, 60, "Contrat de 5 à 10", "destructiveHint · scope trips.book · idempotency key K")
c4.annotation(d, "risque", 730, 715, 330, 60, "✕ Une nouvelle clé après un timeout",
              "pourrait créer une double réservation", genre="risque")
d.text("note", 40, 790, 1020, 30,
       "Après un timeout, le résultat est inconnu, pas négatif : on rappelle avec la même clé K.",
       size=14, italic=True, color="#475569")
c4.libelle_legende(d, "note", "Contrat de l'outil")
c4.legende(d, 40, 835, largeur_case=148)
