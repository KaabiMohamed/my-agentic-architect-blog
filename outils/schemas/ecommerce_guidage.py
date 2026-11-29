from schemas import Diagram

d = Diagram("Guider la conversation avec les facets", 1080, 700, name="Guidage par les facets")

X = {"client": 160, "agent": 520, "outil": 880}
d.box("client", 60, 90, 200, 60, "Client", kind="humain")
d.box("agent", 420, 90, 200, 60, "Agent", kind="agent", sub="formule, ne choisit pas seul")
d.box("outil", 780, 90, 200, 60, "search_products", kind="outil", sub="moteur déterministe")
for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 150), p1=(cx, 615), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "client", "agent", 195, "1 · « des chaussures de trail »")
msg("m2", "agent", "outil", 240, "2 · search(query: « chaussures trail »)")
msg("m3", "outil", "agent", 285, "3 · 26 résultats + facets", dashed=True)
d.box("facets", 600, 300, 400, 74, "suggestedClarification : terrain", kind="note", size=13,
      sub="terrain : montagne 15 · chemin 11\nsize : 41 · 42 · 43")
msg("m4", "agent", "client", 410, "4 · « Montagne ou chemin ? Quelle pointure ? »", color="#4f46e5", width=2.4)
msg("m5", "client", "agent", 455, "5 · « montagne, 42 »", dashed=True)
msg("m6", "agent", "outil", 500, "6 · search(…, terrain: montagne, size: 42)")
msg("m7", "outil", "agent", 545, "7 · 6 résultats", dashed=True)
msg("m8", "agent", "client", 590, "8 · compare les 3 meilleurs, avec leurs écarts")

d.text("note", 40, 635, 1000, 50,
       "Le serveur choisit la facet la plus discriminante ; le modèle formule la question.\n"
       "Le choix est déterministe et testable, la formulation reste naturelle.",
       size=14, italic=True, color="#475569")
