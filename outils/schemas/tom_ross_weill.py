"""Les quatre operating models de Ross, Weill et Robertson (schéma conceptuel)."""
from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Quatre operating models selon le MIT CISR", 1100, 660, name="TOM, matrice Ross Weill")
d.text("sous-titre", 32, 62, 1040, 24,
       "Deux questions : faut-il que les unités partagent leurs données ? Faut-il qu'elles fassent pareil ?",
       size=14, color="#475569")

X0, Y0, W, H = 200, 120, 420, 190
cases = [
    ("coord", 0, 0, "Coordination", "données partagées, processus libres\nvue client unique, systèmes locaux\nex. : banque de détail multi-produits", "agent"),
    ("unif", 1, 0, "Unification", "données partagées, processus standard\nERP ou plateforme unique, contrôle central\nex. : compagnie aérienne", "outil"),
    ("diver", 0, 1, "Diversification", "unités autonomes, peu en commun\nservices partagés minimaux\nex. : conglomérat", "service"),
    ("repli", 1, 1, "Réplication", "processus standard, données locales\nmême modèle copié par unité\nex. : franchise, réseau d'agences", "donnees"),
]
for id_, cx, cy, lab, sub, kind in cases:
    d.box(id_, X0 + cx * (W + 20), Y0 + cy * (H + 20), W, H, lab, kind=kind, sub=sub, size=17)

d.text("axe-y-titre", 32, 120, 150, 60, "Intégration\ndes processus\n(données partagées)", size=13, color="#475569")
d.text("axe-y-haut", 32, Y0 + H // 2 - 10, 150, 24, "haute", size=13, color="#475569")
d.text("axe-y-bas", 32, Y0 + H + 20 + H // 2 - 10, 150, 24, "basse", size=13, color="#475569")
d.text("axe-x-g", X0, Y0 + 2 * H + 32, W, 24, "basse", size=13, color="#475569")
d.text("axe-x-d", X0 + W + 20, Y0 + 2 * H + 32, W, 24, "haute", size=13, color="#475569")
d.text("axe-x-titre", X0, Y0 + 2 * H + 56, 2 * W + 20, 24, "Standardisation des processus (faire pareil partout)", size=13, color="#475569")
d.text("note", 32, 592, 1040, 44,
       "Le quadrant dicte l'architecture cible : plateforme unique en unification, données partagées en coordination,\ngabarits réutilisables en réplication, services partagés minimaux en diversification.",
       size=14, italic=True, color="#475569")
