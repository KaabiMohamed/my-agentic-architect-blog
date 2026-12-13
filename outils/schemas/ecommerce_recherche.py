from schemas import Diagram

TYPE_SCHEMA = "processus"

d = Diagram("Recherche de produits : le modèle comprend, le moteur trouve", 1080, 600, name="Recherche de produits")

d.box("client", 40, 100, 120, 64, "Client", kind="humain")
d.box("agent", 300, 95, 200, 74, "Agent", kind="agent", sub="comprend la demande,\npose une question si ambiguë")
d.box("exemple", 600, 95, 440, 74, "« Des chaussures de trail en 42, moins de 100 € »", kind="note", size=13,
      sub="query: « chaussures trail » · size: 42 · maxPrice: 100")

d.edge("demande", "client", "agent", "demande", exit=(1, 0.3), entry=(0, 0.3), offset=(0, -13))
d.edge("reponse", "agent", "client", "compare, explique", exit=(0, 0.75), entry=(1, 0.75), dashed=True, offset=(0, 14))
d.edge("ex", "agent", "exemple", exit=(1, 0.5), entry=(0, 0.5), dashed=True, arrow="none", color="#ca8a04")

d.frame("moteur", 40, 225, 1000, 280, "Derrière search_products : le moteur de recherche", kind="systeme")
etapes = [
    ("norm", "Normaliser", "synonymes, tailles,\nunités, devises"),
    ("retrieval", "Retrieval hybride", "lexical + vectoriel"),
    ("filtre", "Filtrer", "stock, prix, taille"),
    ("rerank", "Reranker", "pertinence +\nrègles métier"),
    ("sortie", "Réponse compacte", "5 items, facets,\nrelaxations"),
]
for i, (id, label, sub) in enumerate(etapes):
    x = 60 + i * 195
    d.box(id, x, 270, 170, 76, label, kind="outil" if id != "sortie" else "agent", size=14, sub=sub)
    if i:
        d.edge(f"p{i}", etapes[i - 1][0], id, exit=(1, 0.5), entry=(0, 0.5))

d.box("index", 265, 395, 150, 82, "Search index", kind="donnees", shape="cylinder", size=13, sub="texte + embeddings")
d.box("stock", 460, 395, 150, 82, "Stock (WMS)", kind="donnees", shape="cylinder", size=13, sub="quasi temps réel")
d.edge("r-i", "retrieval", "index", exit=(0.5, 1), entry=(0.5, 0), start_arrow="block")
d.edge("f-s", "filtre", "stock", exit=(0.5, 1), entry=(0.5, 0), start_arrow="block")

d.edge("call", "agent", "norm", "search_products(query, filtres)", exit=(0.5, 1), entry=(0.5, 0),
       points=[(400, 205), (145, 205)], at=0.1, offset=(0, -12))
d.edge("retour", "sortie", "agent", "résultats", exit=(0.5, 0), entry=(1, 0.75), points=[(925, 192), (550, 192), (550, 150.5)],
       dashed=True, at=-0.3, offset=(0, -12))

d.text("note", 40, 530, 1000, 50,
       "L'agent ne cite que des produits renvoyés par l'outil. Le moteur reste déterministe, testable et bon marché ;\n"
       "le modèle sert à comprendre la demande et à expliquer les résultats.",
       size=14, italic=True, color="#475569")
