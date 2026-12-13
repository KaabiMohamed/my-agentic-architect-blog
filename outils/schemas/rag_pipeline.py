from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Pipeline RAG : l'ingestion prépare, la requête sélectionne", 1160, 650, name="Pipeline RAG")

# --- Ingestion -------------------------------------------------------------
d.frame("ing", 30, 75, 900, 165, "Ingestion (hors ligne, à chaque version d'un document)", kind="zone")
ing = [
    ("src", "Sources", "CGV, politiques,\nFAQ", "externe"),
    ("extr", "Extraire", "texte + structure", "outil"),
    ("chunk", "Chunker", "par section,\nchevauchement", "outil"),
    ("enrich", "Enrichir", "version, tenant,\ncontexte du chunk", "outil"),
    ("emb", "Embedding", "modèle fixé\net versionné", "outil"),
]
for i, (id, label, sub, kind) in enumerate(ing):
    x = 50 + i * 175
    d.box(id, x, 125, 150, 80, label, kind=kind, sub=sub, size=14)
    if i:
        d.edge(f"i{i}", ing[i - 1][0], id, exit=(1, 0.5), entry=(0, 0.5))

# --- Index partagé -----------------------------------------------------------
d.box("index", 960, 235, 170, 110, "Postgres", kind="donnees", shape="cylinder", size=14,
      sub="pgvector (HNSW)\nfull-text (GIN)\nmétadonnées, droits")
d.edge("e-idx", "emb", "index", "upsert", exit=(1, 0.5), entry=(0.5, 0), points=[(1045, 165)], at=-0.2, offset=(0, -12))

# --- Requête ------------------------------------------------------------------
d.frame("req", 30, 385, 1100, 175, "Requête (en ligne, à chaque question)", kind="systeme")
req = [
    ("q", "Question", "+ identité", "humain", 50, 120),
    ("rew", "Réécrire", "historique,\nfiltres", "outil", 200, 140),
    ("hyb", "Recherche hybride", "lexical + vectoriel\nWHERE tenant", "outil", 370, 175),
    ("rrf", "Fusion", "RRF", "outil", 575, 110),
    ("rerank", "Reranker", "40 → 5 chunks", "outil", 715, 140),
    ("llm", "Modèle", "répond avec\ncitations", "agent", 885, 140),
]
for i, (id, label, sub, kind, x, w) in enumerate(req):
    d.box(id, x, 435, w, 80, label, kind=kind, sub=sub, size=14)
    if i:
        d.edge(f"r{i}", req[i - 1][0], id, exit=(1, 0.5), entry=(0, 0.5))

d.edge("e-search", "hyb", "index", "top 50 + top 50", exit=(0.5, 0), entry=(0, 0.6), points=[(457.5, 301)],
       start_arrow="block", at=0.2, offset=(0, -12))

d.text("note", 30, 585, 1100, 50,
       "Les droits sont posés à l'ingestion et appliqués dans la requête, avec l'identité de l'utilisateur.\n"
       "Le contenu récupéré entre dans le contexte comme une donnée délimitée, jamais comme une instruction.",
       size=14, italic=True, color="#475569")
