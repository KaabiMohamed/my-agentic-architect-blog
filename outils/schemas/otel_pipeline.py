from schemas import Diagram

d = Diagram("OpenTelemetry : de l'application au backend", 1160, 640, name="Pipeline OpenTelemetry")

# Applications instrumentées
d.frame("apps", 30, 80, 270, 450, "Applications instrumentées", kind="systeme")
apps = [
    ("booking", "booking-service", "agent Java · zéro code"),
    ("mcp", "MCP server", "Spring Boot · Micrometer + OTel"),
    ("disr", "disruption-agent", "SDK · spans métier manuels"),
]
for i, (id, label, sub) in enumerate(apps):
    d.box(id, 50, 125 + i * 125, 230, 72, label, kind="service", size=14, sub=sub)

# Collectors
d.box("cagent", 350, 255, 210, 110, "Collector agent", kind="outil", size=14,
      sub="DaemonSet · un par nœud\nreceiver OTLP · batch\nattributs Kubernetes")
d.box("cgw", 620, 200, 230, 220, "Collector gateway", kind="agent", size=14,
      sub="pool central\nload balancing par trace_id\ntail sampling\nmasquage des PII\nroutage par tenant\nquotas")

# Backends
d.frame("back", 900, 80, 230, 450, "Backends (au choix)", kind="zone")
backs = [
    ("tr", "Traces", "Tempo · Jaeger"),
    ("me", "Métriques", "Prometheus · Mimir"),
    ("lo", "Logs", "Loki · Elastic"),
    ("apm", "APM du marché", "via OTLP"),
]
for i, (id, label, sub) in enumerate(backs):
    d.box(id, 915, 120 + i * 100, 200, 64, label, kind="donnees", size=14, sub=sub)

# Flux
for i, (id, _, _) in enumerate(apps):
    y = 161 + i * 125
    d.edge(f"e-{id}", id, "cagent", None, exit=(1, 0.5), entry=(0, 0.25 + i * 0.25),
           points=[(320, y), (320, 255 + 110 * (0.25 + i * 0.25))], at=-0.3)
d.edge("e-agw", "cagent", "cgw", "OTLP", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -12))
for i, (id, _, _) in enumerate(backs):
    y = 152 + i * 100
    d.edge(f"e-gw-{id}", "cgw", id, exit=(1, 0.2 + i * 0.2), entry=(0, 0.5),
           points=[(875, 200 + 220 * (0.2 + i * 0.2)), (875, y)])

d.text("note", 30, 560, 1100, 60,
       "Le code ne connaît que l'API OpenTelemetry. Changer de backend, masquer une donnée ou durcir l'échantillonnage\nse fait dans la configuration des Collectors, sans redéployer les applications.",
       size=14, italic=True, color="#475569")
