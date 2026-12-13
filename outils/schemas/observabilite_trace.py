from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Une trace de bout en bout : un tour de l'assistant de voyage", 1160, 770, name="Trace de bout en bout")

# Bandeau : la propagation du contexte de trace
comps = [
    ("c-agent", "Assistant", "harness + modèle", "agent"),
    ("c-mcp", "MCP server", "tool handlers", "outil"),
    ("c-orch", "Adapters", "cache · orchestrator", "service"),
    ("c-back", "Backends", "GDS / NDC · pricing", "externe"),
]
for i, (id, label, sub, kind) in enumerate(comps):
    d.box(id, 40 + i * 300, 80, 190, 56, label, kind=kind, sub=sub, size=14)
for a, b in zip(comps, comps[1:]):
    d.edge(f"p-{a[0]}", a[0], b[0], "traceparent", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14), size=12)

# Waterfall
d.frame("wf", 30, 160, 1100, 515, "Trace 4bf92f… · spans", kind="zone")

T0, PX = 450, 72  # x du temps 0, pixels par seconde
Y0, RH = 205, 36

rows = [
    # (libellé, indentation, début s, fin s, kind)
    ("invoke_agent · tour du voyageur", 0, 0.0, 5.6, "agent"),
    ("chat · modèle (plan)", 1, 0.0, 1.2, "agent"),
    ("execute_tool search_offers", 1, 1.2, 2.6, "agent"),
    ("tools/call search_offers", 2, 1.25, 2.55, "outil"),
    ("Search cache · miss", 3, 1.3, 1.42, "donnees"),
    ("GDS / NDC shopping", 3, 1.42, 2.5, "externe"),
    ("chat · modèle (choix)", 1, 2.6, 3.5, "agent"),
    ("execute_tool reprice_offer", 1, 3.5, 4.3, "agent"),
    ("tools/call reprice_offer", 2, 3.55, 4.25, "outil"),
    ("Pricing · repricing", 3, 3.6, 4.2, "externe"),
    ("chat · modèle (réponse)", 1, 4.3, 5.6, "agent"),
]
for i, (label, ind, t0, t1, kind) in enumerate(rows):
    y = Y0 + i * RH
    d.text(f"l{i}", 50 + ind * 22, y + 3, 380, 20, label, size=13, bold=(ind == 0))
    d.box(f"b{i}", T0 + t0 * PX, y + 4, max((t1 - t0) * PX, 6), 20, "", kind=kind, shape="rect")

# Axe du temps
ya = Y0 + len(rows) * RH + 8
d.edge("axe", None, None, p0=(T0, ya), p1=(T0 + 6 * PX, ya), arrow="none", color="#94a3b8", width=1.2)
for s in range(0, 7):
    d.text(f"t{s}", T0 + s * PX - 15, ya + 6, 30, 16, f"{s} s", size=11, color="#475569", align="center")

# Attributs (colonne de droite)
NX = 905
d.text("n-h", NX, 200, 210, 20, "Ce que portent les spans", size=13, bold=True, color="#4338ca")
d.text("n1", NX, 228, 215, 120,
       "chat\n· gen_ai.operation.name\n· gen_ai.request.model\n· gen_ai.usage.input_tokens\n· gen_ai.usage.output_tokens",
       size=12, color="#0f172a")
d.text("n2", NX, 352, 215, 80,
       "execute_tool\n· gen_ai.tool.name\n· statut, code d'erreur",
       size=12, color="#0f172a")
d.text("n3", NX, 436, 215, 120,
       "côté plateforme\n· tenant, voyageur (pseudonyme)\n· offerId, idempotency key\n· cache hit / miss\n· retries, timeout",
       size=12, color="#0f172a")
d.text("n4", NX, 562, 215, 60,
       "noms d'attributs : conventions\nGenAI d'OpenTelemetry (en évolution)",
       size=11, italic=True, color="#475569")

# Légende
leg = [("agent", "assistant (modèle, tool calls)"), ("outil", "MCP server"), ("donnees", "cache"), ("externe", "backend")]
for i, (kind, label) in enumerate(leg):
    x = 50 + i * 260
    d.box(f"lg{i}", x, 643, 22, 14, "", kind=kind, shape="rect")
    d.text(f"lgt{i}", x + 30, 640, 220, 18, label, size=12, color="#475569")

d.text("note", 40, 692, 1080, 60,
       "Le temps passé dans le modèle et le temps passé dans les outils se lisent sur la même trace :\n"
       "un tour lent s'explique span par span, et le coût se somme sur les spans chat.",
       size=14, italic=True, color="#475569")
