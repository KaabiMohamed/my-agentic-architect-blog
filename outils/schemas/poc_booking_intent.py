from schemas import Diagram, MUTED

TYPE_SCHEMA = "etats"

d = Diagram("PoC MCP server · l'intention de réservation et ses états", 1240, 770, name="États de BookingIntent")

# Entrée d'un appel create_booking
d.box("appel", 30, 225, 140, 60, "create_booking", kind="externe", shape="ellipse", size=14)
d.box("cle", 220, 215, 220, 80, "Clé déjà connue ?", kind="service", size=15, sub="idempotency key + empreinte")
d.box("prix", 545, 215, 220, 80, "Prix = expectedPrice ?", kind="service", size=15, sub="revalidé avant toute écriture")

# Erreurs sans état
d.box("conflit", 220, 80, 220, 70, "IDEMPOTENCY_CONFLICT", kind="risque", size=14, sub="même clé, autre payload")
d.box("pc", 545, 80, 220, 70, "PRICE_CHANGED", kind="risque", size=14, sub="ni intention, ni approval")

d.edge("e0", "appel", "cle", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e1", "cle", "prix", "non", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "cle", "conflit", "oui, autre empreinte", exit=(0.5, 0), entry=(0.5, 1), offset=(80, 0))
d.edge("e3", "prix", "pc", "non", exit=(0.5, 0), entry=(0.5, 1), offset=(24, 0))

# États de l'intention
d.frame("etats", 20, 360, 1200, 340, "États de l'intention, dans l'idempotency store", kind="systeme")

d.box("note", 40, 420, 440, 190, "Rappel avec la même clé et la même empreinte", kind="note", size=14,
      sub="rien n'est rejoué : l'état connu est relu\n"
          "AWAITING_APPROVAL → statut d'approval relu\n"
          "IN_PROGRESS → IN_PROGRESS\n"
          "CONFIRMED → même PNR, aucune nouvelle réservation\n"
          "FAILED → même erreur, aucune nouvelle tentative")

d.box("await", 540, 420, 230, 100, "AWAITING_APPROVAL", kind="humain", size=14,
      sub="réponse PENDING_APPROVAL\napproval demandée hors MCP,\nliée à (clé, empreinte)")
d.box("prog", 910, 420, 280, 100, "IN_PROGRESS", kind="agent", size=14,
      sub="un seul appel réserve\ntimeout dépassé : réponse IN_PROGRESS,\nl'agent rappelle avec la même clé")
d.box("fail", 600, 610, 260, 70, "FAILED", kind="risque", size=14, sub="échec mémorisé sur la clé")
d.box("ok", 960, 610, 230, 70, "CONFIRMED", kind="outil", size=14, sub="PNR")

d.edge("e4", "cle", "note", "oui, même empreinte", exit=(0.5, 1), entry=((330 - 40) / 440, 0), dashed=True,
       offset=(78, -10))
d.edge("e5", "prix", "await", "oui : insertion atomique", exit=(0.5, 1), entry=(0.5, 0), offset=(0, -12))
d.edge("e6", "await", "prog", "APPROVED\ncompare-and-set", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -26))
d.edge("e7", "await", "fail", "DENIED · EXPIRED", exit=(0.5, 1), entry=((655 - 600) / 260, 0), offset=(-70, 0))
d.edge("e8", "prog", "ok", "réservation faite", exit=(0.592, 1), entry=(0.5, 0), offset=(62, 0))
d.edge("e9", "prog", "fail", "refus fournisseur :\nPAYMENT_DECLINED,\nPRICE_CHANGED…", exit=(0.05, 1),
       entry=(1, 0.5), points=[(924, 645)], at=-0.35, offset=(-2, 0))

d.text("legend", 20, 715, 1200, 44,
       "Le serveur tranche, pas le modèle : la clé indexe l'intention, l'empreinte détecte une clé réutilisée, le compare-and-set\n"
       "garantit qu'un seul appel déclenche la réservation. En production : contrainte d'unicité et mise à jour conditionnelle en base.",
       size=13, italic=True, color=MUTED)
