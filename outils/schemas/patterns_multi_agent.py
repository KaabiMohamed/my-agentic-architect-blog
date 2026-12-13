from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Patterns multi-agent : qui décide de la suite ?", 1180, 790, name="Patterns multi-agent")

W, H = 270, 310
COLS = [30, 320, 610, 900]
ROWS = [75, 405]


def panel(i, label, caption, kind):
    px, py = COLS[i % 4], ROWS[i // 4]
    d.frame(f"f{i}", px, py, W, H, label, kind=kind)
    d.text(f"c{i}", px + 12, py + 250, W - 24, 50, caption, size=12, italic=True, color="#475569", align="center")
    return px, py, px + W / 2


def down(id, a, b, **kw):
    d.edge(id, a, b, exit=(0.5, 1), entry=(0.5, 0), **kw)


# 1. Prompt chaining
px, py, cx = panel(0, "1 · Prompt chaining", "étapes fixes, un contrôle\nen code entre deux appels", "zone")
d.box("pc1", cx - 85, py + 45, 170, 42, "Appel 1", kind="agent", size=13)
d.box("pc2", cx - 85, py + 115, 170, 42, "Gate (code)", kind="service", shape="rect", size=13)
d.box("pc3", cx - 85, py + 185, 170, 42, "Appel 2", kind="agent", size=13)
down("pce1", "pc1", "pc2")
down("pce2", "pc2", "pc3")

# 2. Routing
px, py, cx = panel(1, "2 · Routing", "un classifier choisit\nla branche spécialisée", "zone")
d.box("ro", cx - 85, py + 50, 170, 44, "Router", kind="agent", size=13, sub=None)
for j, lab in enumerate(["Search", "Servicing", "Disruption"]):
    d.box(f"ro{j}", px + 12 + j * 84, py + 160, 78, 44, lab, kind="agent", size=12)
    d.edge(f"roe{j}", "ro", f"ro{j}", exit=(0.25 + j * 0.25, 1), entry=(0.5, 0))

# 3. Parallelization
px, py, cx = panel(2, "3 · Parallelization", "sectioning (tâches distinctes)\nou voting (même tâche, n fois)", "zone")
d.box("pa", cx - 85, py + 45, 170, 42, "Découpage (code)", kind="service", shape="rect", size=13)
for j in range(3):
    d.box(f"pa{j}", px + 18 + j * 84, py + 115, 66, 42, "LLM", kind="agent", size=12)
    d.edge(f"pae{j}", "pa", f"pa{j}", exit=(0.25 + j * 0.25, 1), entry=(0.5, 0))
    d.edge(f"paf{j}", f"pa{j}", "pz", exit=(0.5, 1), entry=(0.25 + j * 0.25, 0))
d.box("pz", cx - 85, py + 185, 170, 42, "Agrégation (code)", kind="service", shape="rect", size=13)

# 4. Orchestrator-workers
px, py, cx = panel(3, "4 · Orchestrator-workers", "les sous-tâches sont décidées\npar le modèle à l'exécution", "zone")
d.box("or", cx - 85, py + 45, 170, 42, "Orchestrator", kind="agent", size=13)
for j in range(3):
    d.box(f"or{j}", px + 18 + j * 84, py + 115, 66, 42, "Worker", kind="agent", size=12)
    d.edge(f"ore{j}", "or", f"or{j}", exit=(0.25 + j * 0.25, 1), entry=(0.5, 0), dashed=True)
    d.edge(f"orf{j}", f"or{j}", "oz", exit=(0.5, 1), entry=(0.25 + j * 0.25, 0))
d.box("oz", cx - 85, py + 185, 170, 42, "Synthèse", kind="agent", size=13)

# 5. Evaluator-optimizer
px, py, cx = panel(4, "5 · Evaluator-optimizer", "boucle bornée : produire,\ncritiquer, corriger", "zone")
d.box("eg", px + 12, py + 70, 92, 56, "Générateur", kind="agent", size=13)
d.box("ev", px + 166, py + 70, 92, 56, "Évaluateur", kind="agent", size=13)
d.edge("ee1", "eg", "ev", "proposition", exit=(1, 0.3), entry=(0, 0.3), offset=(0, -13), size=11)
d.edge("ee2", "ev", "eg", "critique", exit=(0, 0.75), entry=(1, 0.75), dashed=True, offset=(0, 13), size=11)
d.box("eo", px + 158, py + 185, 108, 42, "Sortie", kind="externe", size=13)
d.edge("ee3", "ev", "eo", "accepté", exit=(0.5, 1), entry=(0.5, 0), offset=(30, 0), size=11)

# 6. Supervisor hiérarchique
px, py, cx = panel(5, "6 · Supervisor hiérarchique", "un supervisor délègue\net reprend la main à chaque fois", "systeme")
d.box("su", cx - 75, py + 45, 150, 42, "Supervisor", kind="agent", size=13)
for j in range(2):
    d.box(f"su{j}", px + 15 + j * 130, py + 115, 110, 42, "Sous-supervisor", kind="agent", size=11)
    d.edge(f"sue{j}", "su", f"su{j}", exit=(0.3 + j * 0.4, 1), entry=(0.5, 0), start_arrow="block")
    for k in range(2):
        n = 2 * j + k
        d.box(f"sw{n}", px + 12 + n * 64, py + 185, 54, 42, "Agent", kind="agent", size=11)
        d.edge(f"swe{n}", f"su{j}", f"sw{n}", exit=(0.3 + k * 0.4, 1), entry=(0.5, 0), start_arrow="block")

# 7. Handoffs
px, py, cx = panel(6, "7 · Handoffs", "l'agent qui reçoit la main\nprend la conversation", "systeme")
d.box("hu", cx - 60, py + 45, 120, 42, "Utilisateur", kind="humain", size=13)
for j, lab in enumerate(["Agent A", "Agent B", "Agent C"]):
    d.box(f"ha{j}", px + 15 + j * 87, py + 165, 66, 42, lab, kind="agent", size=11)
d.edge("hue", "hu", "ha1", "conversation", exit=(0.5, 1), entry=(0.5, 0), start_arrow="block", size=11, offset=(0, -6))
d.edge("he1", "ha0", "ha1", exit=(1, 0.5), entry=(0, 0.5))
d.edge("he2", "ha1", "ha2", exit=(1, 0.5), entry=(0, 0.5))
d.text("hlab", px + 15, py + 212, 240, 20, "transfer_to_…", size=11, color="#475569", align="center")

# 8. Swarm
px, py, cx = panel(7, "8 · Swarm", "pas de centre : chaque agent\npeut passer la main à un autre", "systeme")
d.box("s0", cx - 45, py + 50, 90, 42, "Agent", kind="agent", size=12)
d.box("s1", px + 25, py + 170, 90, 42, "Agent", kind="agent", size=12)
d.box("s2", px + 155, py + 170, 90, 42, "Agent actif", kind="accent", size=12)
d.edge("se1", "s0", "s1", start_arrow="block")
d.edge("se2", "s0", "s2", start_arrow="block")
d.edge("se3", "s1", "s2", exit=(1, 0.5), entry=(0, 0.5), start_arrow="block")

d.text("legende", 30, 735, 1120, 40,
       "Cadres gris : les patterns de « Building effective agents » (Anthropic), workflows à plusieurs appels de modèle.\n"
       "Cadres violets : topologies multi-agent, où plusieurs agents ont chacun leur prompt, leurs outils et leur contexte.",
       size=13, italic=True, color="#475569")
