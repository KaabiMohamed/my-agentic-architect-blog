"""Event sourcing : diagramme dynamique C4."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Event sourcing", 1400, 700, name="Fiche event sourcing")

c4.container(d, "cmd", 30, 300, "Appelant", "application", "envoie les commandes : payer, expédier", w=190, h=100)
c4.composant(d, "agg", 310, 300, "Agrégat", "application", "décide, émet", w=200, h=100)
c4.base(d, "store", 610, 240, "Event store", "application",
        "append-only ; flux : v1 commande.créée, v2 article.ajouté, v3 commande.payée, v4 commande.expédiée",
        w=300, h=200)
c4.composant(d, "proj", 1010, 300, "Projection", "application", "abonnée au flux", w=180, h=100)
c4.base(d, "rm", 1235, 280, "Read model", "application", "vue pour lire", w=150, h=140)
c4.container(d, "table", 1010, 100, "Table d'état", "SQL", "UPDATE en place", externe=True, w=240, h=90)

c4.relation(d, "e1", "cmd", "agg", "envoie la\ncommande", n=1, exit=(1, 0.5), entry=(0, 0.5), pos=(226, 312, 80))
c4.relation(d, "e2", "agg", "store", "relit le flux", n=2, reponse=True, exit=(1, 0.3), entry=(0, 90 / 200),
            pos=(518, 300, 90))
c4.relation(d, "e3", "agg", "store", "ajoute v4 si\nversion = 3", n=3, exit=(1, 0.75), entry=(0, 75 / 200 + 0.3),
            pos=(518, 380, 90))
c4.relation(d, "e4", "proj", "store", "lit le nouvel\névénement", n=4, reponse=True, exit=(0, 0.5), entry=(1, 0.55),
            pos=(918, 306, 90))
c4.relation(d, "e5", "proj", "rm", "met à\njour", n=5, exit=(1, 0.5), entry=(0, 0.5), pos=(1194, 310, 40))
c4.relation(d, "naif", "agg", "table", "met à jour la table en place", interdit=True,
            exit=(0.5, 0), entry=(0, 0.5), points=[(410, 145)], pos=(520, 120, 300))

c4.annotation(d, "perte", 30, 480, 520, 58, "✕ L'historique est écrasé",
              "on sait où l'on en est, pas comment on y est arrivé", genre="risque", legende="Ce que le pattern évite")
c4.annotation(d, "prix", 945, 480, 440, 58, "Prix : lire l'état passe par des projections",
              "et chaque événement est un contrat à faire évoluer", legende="Prix à payer")

d.text("note", 30, 560, 1350, 30,
       "L'état courant n'est pas stocké : il se recalcule en rejouant le flux. Le journal donne l'historique, l'audit et le rejeu, sans dual write.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 615, largeur_case=150)
