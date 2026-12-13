"""L'hexagone de l'assistant : diagramme de composants C4 (ports et adaptateurs)."""
import c4

TYPE_SCHEMA = "composants"

d = c4.diagramme("composants", "Hexagone de l'assistant de pré-consultation", 1300, 760, name="Hexagone")

c4.frontiere(d, "app", 130, 80, 1030, 490, "Application de pré-consultation", type_="Container")

# Côté pilotant : adaptateurs posés sur le bord gauche
c4.composant(d, "api", 30, 145, "API", "application", "pilotant : front patient, console", w=200, h=90, size=15)
c4.composant(d, "cli", 30, 245, "CLI locale", "application", "pilotant : converser en développement",
             w=200, h=90, size=15)
c4.composant(d, "tests", 30, 345, "Tests, evals", "application", "pilotant : leur propre racine", w=200, h=90, size=15)

# Cœur : port pilotant, orchestration, domaine
c4.composant(d, "tour", 290, 230, "Traiter un tour", "interface", "port pilotant", w=170, h=110, size=14)
c4.composant(d, "graphe", 520, 130, "Graphe du tour", "LangGraph", "orchestration", w=200, h=90)
c4.groupe(d, "dom", 505, 262, 230, 270, "Domaine pur")
c4.composant(d, "agg", 525, 305, "PreConsultation", "application", "agrégat", w=190, h=90, size=14)
c4.composant(d, "val", 525, 420, "Validation des slots", "application", "service de domaine", w=190, h=90, size=14)

# Ports pilotés
ports = [
    ("p1", 110, "Guards", "port piloté : entrée, réponse"),
    ("p2", 205, "Modèle", "port piloté : slots, réponse, synthèse"),
    ("p3", 300, "Dépôt", "port piloté : agrégat + outbox"),
    ("p4", 395, "Horloge", "port piloté : instant courant"),
]
for id, y, nom, desc in ports:
    c4.composant(d, id, 830, y, nom, "interface", desc, w=160, h=85, size=14)

# Côté piloté : adaptateurs posés sur le bord droit
c4.composant(d, "gw", 1070, 120, "Model gateway", "LiteLLM", "un adaptateur par rôle, vers les fournisseurs",
             w=210, h=160)
c4.composant(d, "pg", 1070, 300, "Dépôt PostgreSQL", "PostgreSQL", "agrégat + outbox", w=210, h=85, size=14)
c4.composant(d, "clk", 1070, 395, "Horloge système", "application", w=210, h=85, size=14)

# Appels à l'exécution : vers l'extérieur
for src, ey, ly in (("api", 0.2, 182), ("cli", 0.5, 262), ("tests", 0.8, 330)):
    c4.relation(d, "c-" + src, src, "tour", "appelle", exit=(1, 0.5), entry=(0, ey), pos=(234, ly, 60))
c4.relation(d, "c-tour", "tour", "graphe", "appelle", exit=(1, 0.3), entry=(0, 0.5),
            points=[(490, 263), (490, 175)], pos=(436, 196, 60))
c4.relation(d, "c-dom", "graphe", "agg", "appelle", exit=(0.5, 1), entry=(0.5, 0), pos=(628, 230, 60))
for id, y, *_ in ports:
    c4.relation(d, "c-" + id, "graphe", id, "appelle", exit=(1, 0.5), entry=(0, 0.5),
                points=[(760, 175), (760, y + 42.5)], pos=(768, y + 22, 60))

# Dépendances du code : l'adaptateur implémente le port, vers l'intérieur
c4.relation(d, "i1", "gw", "p1", "implémente", exit=(0, (152.5 - 120) / 160), entry=(1, 0.5), pos=(994, 132, 76))
c4.relation(d, "i2", "gw", "p2", "implémente", exit=(0, (247.5 - 120) / 160), entry=(1, 0.5), pos=(994, 227, 76))
c4.relation(d, "i3", "pg", "p3", "implémente", exit=(0, 0.5), entry=(1, 0.5), pos=(994, 322, 76))
c4.relation(d, "i4", "clk", "p4", "implémente", exit=(0, 0.5), entry=(1, 0.5), pos=(994, 417, 76))

c4.annotation(d, "faux", 830, 590, 450, 56, "En test : un faux par port",
              "faux scriptés, dépôt en mémoire, horloge fixe")

d.text("note", 30, 665, 1250, 30,
       "À gauche, ce qui appelle l'application ; à droite, ce qu'elle appelle. L'appel va vers l'extérieur ; la dépendance du code, toujours vers l'intérieur. Le domaine ne dépend de rien.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 710, largeur_case=150)
