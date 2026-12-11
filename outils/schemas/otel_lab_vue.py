from schemas import Diagram

d = Diagram("Le lab OpenTelemetry en un coup d'œil", 1240, 500, name="Lab OpenTelemetry")

# Services du lab
d.frame("apps", 20, 50, 600, 360, "Services du lab · agent OpenTelemetry, sans code", kind="systeme")
d.box("bk", 40, 130, 200, 80, "booking-service", kind="service", size=14, sub="POST /bookings\nspans métier + compteur")
d.box("pr", 360, 130, 220, 80, "pricing-service", kind="service", size=14, sub="GET /prices/{offerId}\nlent, en panne ou prix modifié")
d.box("topic", 40, 290, 200, 90, "booking.confirmed", kind="donnees", shape="cylinder", size=14, sub="topic Kafka")
d.box("nt", 360, 295, 220, 80, "notification-service", kind="service", size=14, sub="consomme les réservations")

d.edge("e-http", "bk", "pr", "HTTP · traceparent", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e-pub", "bk", "topic", "publie · contexte en header", exit=(0.5, 1), entry=(0.5, 0), offset=(0, 0))
d.edge("e-cons", "topic", "nt", "consomme", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))

# Image grafana/otel-lgtm
d.frame("lgtm", 660, 50, 560, 360, "Image grafana/otel-lgtm · un seul conteneur", kind="zone")
d.box("col", 690, 130, 170, 250, "Collector", kind="outil", size=14, sub="reçoit OTLP\nroute chaque signal\nvers son stockage")
backs = [
    ("tempo", "Tempo", "traces"),
    ("loki", "Loki", "logs"),
    ("prom", "Prometheus", "métriques"),
]
for i, (id, label, sub) in enumerate(backs):
    y = 130 + i * 90
    d.box(id, 910, y, 140, 70, label, kind="donnees", size=14, sub=sub)
    d.edge(f"e-col-{id}", "col", id, exit=(1, (y + 35 - 130) / 250), entry=(0, 0.5))
d.box("graf", 1090, 130, 110, 250, "Grafana", kind="agent", size=14, sub="recherche\ncorrélation\ndashboards")
for i, (id, _, _) in enumerate(backs):
    y = 130 + i * 90 + 35
    d.edge(f"e-{id}-graf", id, "graf", exit=(1, 0.5), entry=(0, (y - 130) / 250))

# Export OTLP des trois services
d.edge("o-bk", "bk", "col", "OTLP", exit=(0.8, 0), entry=(0.5, 0),
       points=[(200, 100), (775, 100)], dashed=True, color="#059669", at=0.1, offset=(0, -12))
d.edge("o-pr", "pr", "col", "OTLP", exit=(1, 0.5), entry=(0, 0.16), dashed=True, color="#059669", offset=(0, -12))
d.edge("o-nt", "nt", "col", "OTLP", exit=(1, 0.5), entry=(0, 0.82), dashed=True, color="#059669", offset=(0, -12))

d.text("note", 20, 440, 1200, 70,
       "Traits pleins : les appels métier, qui portent le contexte de trace. Pointillés : la télémétrie (traces, métriques, logs) envoyée en OTLP.\nL'image tout-en-un sert au poste de développement et aux démos ; en production, chaque brique s'opère séparément.",
       size=14, italic=True, color="#475569")
