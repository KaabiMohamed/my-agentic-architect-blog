"""Propagation du contexte OpenTelemetry : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Propagation du contexte : HTTP puis Kafka", 1400, 760,
                 name="Propagation OpenTelemetry")

W, H = 230, 100
c4.container(d, "client", 30, 80, "Assistant", "application", "client MCP", agent=True, w=W, h=H, size=14)
c4.container(d, "gw", 310, 80, "API gateway", "application", "span serveur", w=W, h=H, size=14)
c4.container(d, "bk", 590, 80, "booking-service", "Java, agent OpenTelemetry", "span serveur et span producer",
             w=W + 20, h=H, size=14)
c4.base(d, "topic", 880, 70, "booking.confirmed", "Kafka", "topic", w=W, h=H + 10, size=14)
c4.container(d, "cons", 1150, 80, "notification-service", "Java, agent OpenTelemetry", "consumer",
             w=W, h=H, size=14)
for e in ("client", "gw", "bk", "topic", "cons"):
    c4.ligne_de_vie(d, e, 400)

c4.message(d, "m1", "client", "gw", 230, "appelle avec traceparent", "HTTP", n=1)
c4.message(d, "m2", "gw", "bk", 280, "transmet l'appel avec traceparent", "HTTP", n=2)
c4.message(d, "m3", "bk", "topic", 330, "publie, contexte en header", "Kafka", n=3)
c4.message(d, "m4", "cons", "topic", 380, "poll, relit le header", "Kafka", n=4)

c4.annotation(d, "fmt", 30, 425, 520, 110, "En-tête W3C traceparent",
              "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01\nversion · trace_id (16 octets) · span parent (8 octets) · flags (01 = échantillonné)\nbaggage : paires clé=valeur métier, en clair, jamais de donnée sensible")
c4.annotation(d, "child", 580, 425, 380, 110, "Message unitaire",
              "le span du consumer est enfant du span producer :\nune seule trace continue")
c4.annotation(d, "link", 990, 425, 380, 110, "Traitement par lot",
              "un span par batch, relié à chaque message\npar un span link : plusieurs traces référencées")
c4.annotation(d, "legacy", 30, 555, 1340, 64, "✕ Maillon qui ne propage pas (MQ legacy, batch, ETL)",
              "l'en-tête est perdu : la suite démarre une nouvelle trace, la chaîne est coupée en deux",
              genre="risque")

d.text("note", 30, 640, 1340, 30,
       "Chaque saut lit le contexte entrant, crée son span, puis injecte le contexte sortant. Un seul maillon muet suffit à casser la trace.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 690, largeur_case=150)
