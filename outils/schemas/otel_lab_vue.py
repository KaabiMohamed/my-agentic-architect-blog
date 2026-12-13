"""Lab OpenTelemetry : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Lab OpenTelemetry", 1400, 740, name="Lab OpenTelemetry")

# Services du lab
c4.frontiere(d, "apps", 20, 90, 690, 470, "Services du lab")
c4.container(d, "bk", 45, 150, "booking-service", "Java, agent OpenTelemetry",
             "POST /bookings ; spans métier et compteur", w=260, h=110)
c4.container(d, "pr", 425, 150, "pricing-service", "Java, agent OpenTelemetry",
             "GET /prices/{offerId} ; lent, en panne ou prix modifié", w=260, h=110)
c4.base(d, "topic", 45, 410, "booking.confirmed", "Kafka", "topic des réservations", w=260, h=120)
c4.container(d, "nt", 425, 420, "notification-service", "Java, agent OpenTelemetry",
             "consomme les réservations", w=260, h=100)

# Image grafana/otel-lgtm
c4.frontiere(d, "lgtm", 760, 90, 620, 470, "Image grafana/otel-lgtm, un seul conteneur")
c4.container(d, "col", 780, 150, "Collector", "OpenTelemetry Collector",
             "reçoit OTLP, route chaque signal vers son stockage", w=210, h=380)
backs = [
    ("tempo", "Tempo", "traces", "écrit les\ntraces"),
    ("loki", "Loki", "logs", "écrit les\nlogs"),
    ("prom", "Prometheus", "métriques", "écrit les\nmétriques"),
]
for i, (id, nom, desc, verbe) in enumerate(backs):
    y = 150 + i * 135
    c4.base(d, id, 1050, y, nom, nom, desc, w=150, h=110)
    c4.relation(d, f"e-col-{id}", "col", id, verbe, exit=(1, (y + 55 - 150) / 380), entry=(0, 0.5),
                pos=(994, y + 14, 60))
c4.container(d, "graf", 1235, 150, "Grafana", "Grafana", "recherche, corrélation, dashboards", w=135, h=380)
for i, (id, *_rest) in enumerate(backs):
    y = 150 + i * 135 + 55
    c4.relation(d, f"e-graf-{id}", "graf", id, "lit", reponse=True, exit=(0, (y - 150) / 380), entry=(1, 0.5),
                pos=(1206, y - 24, 30))

# Échanges métier
c4.relation(d, "e-http", "bk", "pr", "appelle, traceparent\nen en-tête", "HTTP", exit=(1, 0.5), entry=(0, 0.5),
            pos=(312, 165, 120))
c4.relation(d, "e-pub", "bk", "topic", "publie la réservation,\ncontexte en header", "Kafka",
            exit=(0.5, 1), entry=(0.5, 0), pos=(182, 310, 170))
c4.relation(d, "e-cons", "nt", "topic", "consomme", "Kafka", exit=(0, 0.5), entry=(1, 0.5), pos=(318, 448, 100))

# Export OTLP des trois services
c4.relation(d, "o-bk", "bk", "col", "envoie traces, métriques, logs", "OTLP", exit=(0.92, 0), entry=(0.5, 0),
            points=[(284, 70), (885, 70)], pos=(340, 48, 260))
c4.relation(d, "o-pr", "pr", "col", "envoie la\ntélémétrie\n", "OTLP", exit=(1, 0.5), entry=(0, (205 - 150) / 380),
            pos=(692, 150, 80))
c4.relation(d, "o-nt", "nt", "col", "envoie la\ntélémétrie\n", "OTLP", exit=(1, 0.5), entry=(0, (470 - 150) / 380),
            pos=(692, 415, 80))

d.text("note", 20, 585, 1360, 30,
       "L'image tout-en-un sert au poste de développement et aux démos ; en production, chaque brique s'opère séparément.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 645, largeur_case=150)
