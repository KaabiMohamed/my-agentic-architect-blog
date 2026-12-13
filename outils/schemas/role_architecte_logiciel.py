from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Le périmètre de l'architecte logiciel", 1200, 770, name="Rôle de l'architecte logiciel")

d.text("sous-titre", 32, 62, 1140, 24,
       "Un système, de ses containers au code : l'architecte décide, consigne et outille ; l'équipe construit sous ces garde-fous.",
       size=14, color="#475569")

# Au-dessus : l'architecte solution
d.box("as", 40, 100, 1120, 70, "Architecte solution", kind="service", size=17,
      sub="HLD : une solution, plusieurs systèmes · C4 contexte et containers du paysage · ADR de solution")

# L'architecte logiciel et l'équipe
d.box("al", 40, 230, 250, 90, "Architecte logiciel", kind="agent", size=17,
      sub="un système · LLD\nC4 niveaux 2 et 3")
d.box("eq", 40, 440, 250, 90, "Équipe de développement", kind="humain", size=15,
      sub="construit, teste, opère\npropose et discute les ADR")

d.edge("as-al", "as", "al", label="HLD, NFR, contrats entre systèmes",
       exit=(0.1116, 1), entry=(0.5, 0), at=0.0, offset=(125, 0))
d.edge("al-eq", "al", "eq", label="guide, revoit, mentore", exit=(0.5, 1), entry=(0.5, 0))

# Garde-fous
d.frame("gf", 330, 210, 830, 130, "Garde-fous qui relient décision et code", kind="zone")
d.box("adr", 352, 245, 210, 60, "ADR versionnés", kind="note", size=15, sub="pourquoi, options, conséquences")
d.box("ff", 645, 245, 200, 60, "Fitness functions", kind="outil", size=15, sub="contrôles automatiques en CI")
d.box("rev", 935, 245, 205, 60, "Revues", kind="outil", size=15, sub="design, code, dette technique")

d.edge("al-adr", "al", "adr", label="décide", exit=(1, 0.5), entry=(0, 0.5))
d.edge("adr-ff", "adr", "ff", label="outillées", exit=(1, 0.5), entry=(0, 0.5))
d.edge("ff-sys", "ff", None, label="contrôlent chaque build", exit=(0.5, 1), p1=(745, 380), at=0.4)

# Le système
d.frame("sys", 330, 380, 530, 300, "Un système : le périmètre", kind="systeme")
d.text("t-cont", 350, 410, 400, 18, "Containers (C4 niveau 2)", size=13, bold=True, color="#475569")
d.box("c1", 350, 435, 155, 60, "Interface", kind="service", size=15, sub="API, MCP server")
d.box("c2", 522, 435, 155, 60, "Service", kind="service", size=15, sub="logique, workers")
d.box("c3", 694, 435, 155, 60, "Données", kind="donnees", shape="cylinder", size=15, sub="base, files")

d.frame("comp", 350, 520, 500, 140, "Components d'un container (C4 niveau 3)", kind="zone")
d.box("k1", 365, 572, 150, 60, "Domaine", kind="outil", size=15, sub="règles métier")
d.box("k2", 525, 572, 150, 60, "Application", kind="outil", size=15, sub="cas d'usage, ports")
d.box("k3", 685, 572, 150, 60, "Adaptateurs", kind="outil", size=15, sub="protocole, persistance")

d.edge("zoom", "c2", None, exit=(0.5, 1), p1=(599.5, 520), dashed=True, color="#94a3b8", width=1.3)
d.edge("eq-sys", "eq", None, exit=(1, 0.5), p1=(330, 485))

# Attributs de qualité
d.frame("qa", 950, 380, 210, 300, "Attributs de qualité", kind="zone")
qa = [
    "performance, latence",
    "disponibilité, résilience",
    "sécurité",
    "modifiabilité",
    "testabilité, déployabilité",
    "coût d'exploitation",
]
for i, t in enumerate(qa):
    d.text(f"qa{i}", 966, 416 + i * 28, 180, 20, "· " + t, size=14)
d.text("qa-llm", 966, 594, 185, 70, "Avec un LLM : évaluabilité,\ncoût par requête,\nnon-déterminisme",
       size=13, italic=True, color="#4338ca")
d.edge("qa-sys", None, None, label="trade-offs", p0=(950, 530), p1=(860, 530), offset=(0, -16))

d.text("note", 40, 712, 1120, 24,
       "L'architecte logiciel répond d'un système : il arbitre ses qualités, consigne ses décisions et les rend vérifiables dans le code.",
       size=14, italic=True, color="#475569")
