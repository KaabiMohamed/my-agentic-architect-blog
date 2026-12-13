from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Ouvrir la plateforme aux agents · trois architectures de transition", 1120, 300, name="Transitions")

etapes = [("t0", "Existant", "API internes,\npas d'agents", "externe"),
          ("t1", "Transition 1", "MCP lecture seule\nrecherche + prix", "service"),
          ("t2", "Transition 2", "identité déléguée\nconsentement", "service"),
          ("t3", "Cible", "réservation par agent\navec confirmation", "agent")]
for i, (id, label, sub, kind) in enumerate(etapes):
    d.box(id, 40 + i * 270, 100, 220, 110, label, kind=kind, size=16, sub=sub)
for a, b in [("t0", "t1"), ("t1", "t2"), ("t2", "t3")]:
    d.edge(f"{a}{b}", a, b, exit=(1, 0.5), entry=(0, 0.5), width=2)

d.text("note", 40, 250, 1040, 24,
       "Chaque palier est une architecture stable, livrable et utile en soi.",
       size=14, italic=True, color="#475569")
