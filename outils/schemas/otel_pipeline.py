"""Pipeline OpenTelemetry en production : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Pipeline OpenTelemetry", 1400, 700, name="Pipeline OpenTelemetry")

# Applications instrumentées
c4.groupe(d, "apps", 20, 80, 270, 430, "Applications instrumentées")
apps = [
    ("booking", "booking-service", "Java, agent OpenTelemetry", "zéro code"),
    ("mcp", "MCP server", "Spring Boot, Micrometer, OTel", None),
    ("disr", "disruption-agent", "SDK OpenTelemetry", "spans métier manuels"),
]
for i, (id, nom, techno, desc) in enumerate(apps):
    y = 130 + i * 130
    c4.container(d, id, 40, y, nom, techno, desc, w=230, h=100, size=14)
    c4.relation(d, f"e-{id}", id, "cagent", "exporte", "OTLP", exit=(1, 0.5), entry=(0, (y + 50 - 130) / 360),
                pos=(282, y + 26, 110))

# Collectors
c4.container(d, "cagent", 400, 130, "Collector agent", "OpenTelemetry Collector",
             "DaemonSet, un par nœud ; receiver OTLP, batch, attributs Kubernetes", w=220, h=360, size=14)
c4.container(d, "cgw", 710, 130, "Collector gateway", "OpenTelemetry Collector",
             "pool central ; load balancing par trace_id, tail sampling, masquage des PII, routage par tenant, quotas",
             w=230, h=360, size=14)
c4.relation(d, "e-agw", "cagent", "cgw", "relaie", "OTLP", exit=(1, 0.5), entry=(0, 0.5), pos=(625, 284, 80))

# Backends
c4.groupe(d, "back", 1040, 80, 340, 430, "Backends (au choix)")
backs = [
    ("tr", "Traces", "Tempo ou Jaeger", "exporte les\ntraces", None),
    ("me", "Métriques", "Prometheus ou Mimir", "exporte les\nmétriques", None),
    ("lo", "Logs", "Loki ou Elastic", "exporte les\nlogs", None),
]
for i, (id, nom, techno, verbe, _) in enumerate(backs):
    y = 120 + i * 95
    c4.base(d, id, 1065, y, nom, techno, w=290, h=85, size=14)
    c4.relation(d, f"e-gw-{id}", "cgw", id, verbe, exit=(1, (y + 42.5 - 130) / 360), entry=(0, 0.5),
                pos=(950, y + 4, 100))
c4.systeme(d, "apm", 1065, 405, "APM du marché", externe=True, w=290, h=80, size=14)
c4.relation(d, "e-gw-apm", "cgw", "apm", "exporte\n", "OTLP", exit=(1, (445 - 130) / 360), entry=(0, 0.5),
            pos=(950, 409, 100))

d.text("note", 20, 540, 1360, 50,
       "Le code ne connaît que l'API OpenTelemetry. Changer de backend, masquer une donnée ou durcir l'échantillonnage\nse fait dans la configuration des Collectors, sans redéployer les applications.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 620, largeur_case=150)
