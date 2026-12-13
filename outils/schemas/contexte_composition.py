from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("La context window est un budget", 1100, 640, name="Composition du contexte")

d.frame("cw", 40, 80, 500, 480, "Context window, à chaque appel", kind="systeme")

blocs = [
    # id, y, h, label, sub, kind, levier
    ("sys", 120, 52, "System prompt", "rôle, règles · stable, versionné", "agent",
     "Prompt registry, préfixe stable mis en cache"),
    ("tools", 180, 52, "Définitions d'outils", "stable par session", "outil",
     "Moins d'outils à la fois, skills à la demande"),
    ("mem", 248, 52, "Mémoire", "faits d'une session précédente", "donnees",
     "Ne récupérer que le pertinent, par utilisateur"),
    ("docs", 308, 52, "Documents récupérés", "chunks RAG, avec leur source", "donnees",
     "Top-k réduit, reranking, filtres de droits"),
    ("hist", 376, 52, "Historique", "croît à chaque tour", "service",
     "Compaction, fenêtre glissante, état structuré"),
    ("res", 436, 52, "Résultats d'outils", "croissent vite, souvent volumineux", "service",
     "Sorties compactes, effacer les anciens, déporter"),
    ("out", 502, 40, "Réserve pour la réponse", None, "externe",
     "max_tokens dimensionné pour la sortie"),
]
for id, y, h, label, sub, kind, levier in blocs:
    d.box(id, 60, y, 460, h, label, kind=kind, sub=sub, size=14)
    d.box("l-" + id, 640, y + 4, 420, h - 8, levier, kind="note", size=13)
    d.edge("e-" + id, id, "l-" + id, exit=(1, 0.5), entry=(0, 0.5), dashed=True, color="#ca8a04")

d.text("t-stable", 640, 82, 420, 20, "LEVIERS QUAND LE BLOC DÉBORDE", size=13, bold=True, color="#475569")

d.text("note", 40, 580, 1020, 50,
       "En tête, la partie stable (cacheable) ; au milieu, ce qui est sélectionné pour la requête ; en bas, ce qui croît.\n"
       "Ce qui doit survivre à la compaction (identifiants, décisions) vit dans un état structuré réinjecté à chaque tour.",
       size=14, italic=True, color="#475569")
