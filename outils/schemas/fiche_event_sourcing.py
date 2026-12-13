from schemas import Diagram

d = Diagram("Event sourcing en un coup d'œil", 1460, 660, name="Fiche event sourcing")

d.box("cmd", 30, 300, 160, 72, "Commande", kind="service", sub="payer, expédier")
d.box("agg", 300, 300, 190, 72, "Agrégat", kind="outil", sub="décide, émet")

# Le chemin naïf : la table d'état mise à jour en place.
d.box("table", 1100, 90, 240, 60, "Table d'état", kind="externe", sub="UPDATE en place")
d.edge("naif", "agg", "table", exit=(0.5, 0), entry=(0, 0.5), points=[(395, 120)], dashed=True, color="#dc2626")
d.box("perte", 540, 92, 400, 56, "✕ l'historique est écrasé", kind="risque", size=14,
      sub="on sait où l'on en est, pas comment on y est arrivé")

# Le journal, seule source de vérité.
d.frame("store", 600, 200, 340, 330, "Event store · append-only", kind="systeme")
evts = ["v1 · commande.créée", "v2 · article.ajouté", "v3 · commande.payée", "v4 · commande.expédiée"]
for i, e in enumerate(evts):
    d.box(f"ev{i}", 635, 246 + i * 68, 270, 52, e, kind="donnees", size=14)
d.edge("e1", "cmd", "agg", "1 · commande", offset=(0, -14))
d.edge("e2", None, "agg", p0=(635, 272), p1=(490, 315), points=[(530, 272), (530, 315)], dashed=True)
d.text("e2-l", 500, 230, 130, 22, "2 · relit le flux", size=13)
d.edge("e3", None, None, p0=(490, 360), p1=(635, 452), points=[(550, 360), (550, 452)])
d.text("e3-l", 330, 470, 260, 22, "3 · ajoute v4 si version = 3", size=13)

# Les lectures passent par des projections.
d.box("proj", 1010, 300, 170, 72, "Projection", kind="outil", sub="abonnée au flux")
d.box("rm", 1280, 290, 160, 92, "Read model", kind="donnees", shape="cylinder", sub="vue pour lire")
d.edge("e4", None, "proj", "4 · lit", p0=(940, 336), offset=(0, -14))
d.edge("e5", "proj", "rm", "5 · met à jour", offset=(0, -14))
d.box("prix", 1010, 430, 390, 60, "Prix : lire l'état passe par des projections", kind="note", size=14,
      sub="et chaque événement est un contrat à faire évoluer")

d.text("note", 30, 600, 1400, 40,
       "L'état courant n'est pas stocké : il se recalcule en rejouant le flux. Le journal donne l'historique, l'audit et le rejeu, sans dual write.",
       size=14, italic=True, color="#475569")
