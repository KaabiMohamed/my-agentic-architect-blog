from schemas import Diagram

d = Diagram("Trois tool contracts, une seule réservation", 1080, 720, name="Tool contracts booking")

X = {"agent": 170, "mcp": 540, "voyageur": 910}
d.box("agent", 70, 95, 200, 60, "Agent", kind="agent", sub="harness + modèle")
d.box("mcp", 440, 95, 200, 60, "MCP server", kind="outil", sub="plateforme de voyage")
d.box("voyageur", 810, 95, 200, 60, "Voyageur", kind="humain", sub="app mobile")
for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 155), p1=(cx, 640), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


d.frame("lecture", 40, 175, 1000, 185, "Lecture seule", kind="zone")
d.text("lecture-tech", 640, 187, 385, 20, "readOnlyHint · scope trips.read", size=12, color="#475569", align="right")
msg("m1", "agent", "mcp", 235, "1 · search_offers(CDG, JFK, 2026-12-18)")
msg("m2", "mcp", "agent", 270, "offres + offerId + expiresAt", dashed=True)
msg("m3", "agent", "mcp", 305, "2 · reprice_offer(offerId)")
msg("m4", "mcp", "agent", 340, "CONFIRMED · 612 EUR", dashed=True)

d.frame("ecriture", 40, 380, 1000, 245, "Écriture engageante", kind="systeme")
d.text("ecriture-tech", 560, 392, 465, 20, "destructiveHint · scope trips.book · idempotency key K", size=12, color="#4338ca", align="right")
msg("m5", "agent", "mcp", 435, "3 · create_booking(offerId, 612 EUR, K)")
msg("m6", "mcp", "agent", 470, "PENDING_APPROVAL", dashed=True)
msg("m7", "mcp", "voyageur", 505, "4 · demande d'approval (push, CIBA)", color="#db2777")
msg("m8", "voyageur", "mcp", 540, "5 · approuve, hors du modèle", dashed=True, color="#db2777")
msg("m9", "agent", "mcp", 575, "6 · create_booking(…, même K)", color="#4f46e5", width=2.4)
msg("m10", "mcp", "agent", 610, "CONFIRMED · PNR", dashed=True)

d.text("note", 40, 655, 1000, 50,
       "Après un timeout, le résultat est inconnu, pas négatif : on rappelle avec la même clé K.\n"
       "Une nouvelle clé pourrait créer une double réservation.",
       size=14, italic=True, color="#475569")
