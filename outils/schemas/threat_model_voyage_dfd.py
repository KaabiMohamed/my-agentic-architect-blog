from schemas import Diagram

d = Diagram("Threat model voyage : data flow diagram et trust boundaries", 1160, 740, name="Threat model DFD")

# Côté voyageur : hors contrôle de la plateforme
d.frame("tb-ext", 30, 90, 220, 340, "Côté voyageur", kind="frontiere")
d.box("voyageur", 50, 130, 180, 64, "Voyageur", kind="humain", sub="chat · app mobile")
d.box("assistant", 50, 305, 180, 80, "Assistant externe", kind="agent", sub="LLM · MCP client\ntenant tiers")

d.frame("tb-tiers", 30, 470, 220, 150, "Contenu tiers", kind="frontiere")
d.box("contenu", 50, 515, 180, 80, "Emails, PDF, avis", kind="risque", size=14, sub="pages web, descriptions\nfournisseurs")

# Identité
d.frame("tb-idp", 320, 90, 190, 120, "Identité", kind="frontiere")
d.box("idp", 333, 130, 164, 64, "Identity provider", kind="externe", size=14, sub="OIDC · STS")

# Edge
d.frame("tb-edge", 320, 260, 190, 180, "Edge", kind="frontiere")
d.box("gw", 333, 300, 164, 90, "API gateway", kind="service", size=15, sub="TLS · authN\nquotas · rate limiting")

# Plateforme
d.frame("tb-plat", 550, 90, 330, 560, "Plateforme agent-ready", kind="frontiere")
d.box("cache", 565, 130, 95, 70, "Search\ncache", kind="donnees", shape="cylinder", size=13)
d.box("idem", 667, 130, 95, 70, "Idempotency\nstore", kind="donnees", shape="cylinder", size=13)
d.box("approval", 769, 130, 95, 70, "Approval\nservice", kind="humain", size=13)
d.box("mcp", 565, 305, 300, 80, "MCP server", kind="outil", sub="tool handlers · scopes\nvalidation du schéma · token exchange")
d.box("orch", 565, 440, 300, 70, "Orchestrator", kind="agent", size=15, sub="Temporal · booking saga")
d.box("audit", 565, 560, 300, 60, "Audit et traces", kind="note", size=14, sub="OpenTelemetry · audit des écritures")

# Systems of record et partenaires
d.frame("tb-sor", 920, 90, 220, 450, "Systems of record", kind="frontiere")
d.box("gds", 935, 130, 190, 64, "Agrégateur GDS / NDC", kind="externe", size=14, sub="offres, prix")
d.box("booking", 935, 230, 190, 64, "Booking · ticketing", kind="externe", size=14, sub="PNR")
d.box("psp", 935, 330, 190, 64, "PSP", kind="externe", size=14, sub="paiement tokenisé")
d.box("profil", 935, 430, 190, 64, "Profil voyageur", kind="externe", size=14, sub="PII, documents")

# Flux
d.edge("f-v-idp", "voyageur", "idp", None, exit=(1, 0.5), entry=(0, 0.5))
d.text("t-consent", 250, 180, 70, 30, "login\nconsent", size=11, color="#475569", align="center")
d.edge("f-v-a", "voyageur", "assistant", "demande", exit=(0.5, 1), entry=(0.5, 0))
d.edge("f-c-a", "contenu", "assistant", "donnée, pas instruction", exit=(0.5, 0), entry=(0.5, 1), at=0.5, color="#dc2626")
d.edge("f-a-gw", "assistant", "gw", "tools/call\n+ token", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -30))
d.edge("f-gw-mcp", "gw", "mcp", exit=(1, 0.5), entry=(0, 0.5))
d.edge("f-mcp-idp", "mcp", "idp", "token\nexchange", exit=(0, 0.1), entry=(1, 0.5),
       points=[(530, 313), (530, 162)], dashed=True, at=0.02)
d.edge("f-mcp-cache", "mcp", "cache", exit=(0.158, 0), entry=(0.5, 1))
d.edge("f-mcp-idem", "mcp", "idem", exit=(0.4983, 0), entry=(0.5, 1))
d.edge("f-mcp-appr", "mcp", "approval", exit=(0.838, 0), entry=(0.5, 1))
d.edge("f-mcp-orch", "mcp", "orch", "écritures (saga)", exit=(0.5, 1), entry=(0.5, 0))
d.edge("f-orch-audit", "orch", "audit", None, exit=(0.5, 1), entry=(0.5, 0), dashed=True, arrow="none", color="#94a3b8")
d.edge("f-mcp-gds", "mcp", "gds", None, exit=(1, 0.25), entry=(0, 0.5), points=[(890, 325), (890, 162)])
for t in ("booking", "psp", "profil"):
    y = d.boxes[t].cy
    d.edge(f"f-orch-{t}", "orch", t, None, exit=(1, 0.5), entry=(0, 0.5), points=[(905, 475), (905, y)])
d.edge("f-approval", "approval", "voyageur", "approval hors du modèle · push ou CIBA",
       exit=(0.5, 0), entry=(0.8, 0), points=[(816.5, 72), (194, 72)], dashed=True, color="#db2777", at=0.0)

# Franchissements de trust boundaries
for n, (x, y) in enumerate([(285, 345), (530, 345), (920, 162), (285, 162), (140, 450), (285, 72)], start=1):
    d.badge(f"b{n}", x, y, n)

d.text("legende", 40, 668, 1100, 60,
       "Cadres rouges : trust boundaries. Pastilles 1 à 6 : points de franchissement, chacun avec son contrôle (voir le tableau).\n"
       "Les réponses des fournisseurs (descriptions, conditions) reviennent aussi vers l'assistant : c'est du contenu tiers.",
       size=14, italic=True, color="#475569")
