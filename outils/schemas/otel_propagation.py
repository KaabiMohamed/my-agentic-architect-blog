from schemas import Diagram

d = Diagram("Propagation du contexte : HTTP puis Kafka", 1160, 560, name="Propagation OpenTelemetry")

d.box("client", 30, 110, 150, 70, "Assistant", kind="agent", size=14, sub="MCP client")
d.box("gw", 280, 110, 150, 70, "API gateway", kind="service", size=14, sub="span serveur")
d.box("bk", 530, 110, 180, 70, "booking-service", kind="service", size=14, sub="span serveur + producer")
d.box("topic", 790, 110, 160, 70, "booking.confirmed", kind="donnees", size=14, sub="topic Kafka")
d.box("cons", 1020, 110, 120, 70, "notification", kind="service", size=14, sub="consumer")

d.edge("e1", "client", "gw", "traceparent", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e2", "gw", "bk", "traceparent", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e3", "bk", "topic", "header", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e4", "topic", "cons", "poll", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))

d.box("fmt", 30, 240, 520, 110, "En-tête W3C traceparent", kind="note", size=14,
      sub="00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01\nversion · trace_id (16 octets) · span parent (8 octets) · flags (01 = échantillonné)\nbaggage : paires clé=valeur métier, en clair, jamais de donnée sensible")

d.box("child", 600, 240, 250, 110, "Message unitaire", kind="outil", size=14,
      sub="le span du consumer est\nenfant du span producer :\nune seule trace continue")
d.box("link", 880, 240, 250, 110, "Traitement par lot", kind="outil", size=14,
      sub="un span par batch, relié à\nchaque message par un span link :\nplusieurs traces référencées")

d.box("legacy", 30, 390, 1100, 70, "Maillon qui ne propage pas (MQ legacy, batch, ETL)", kind="risque", size=14,
      sub="l'en-tête est perdu : la suite démarre une nouvelle trace, la chaîne est coupée en deux")

d.text("note", 30, 495, 1100, 50,
       "Chaque saut lit le contexte entrant, crée son span, puis injecte le contexte sortant. Un seul maillon muet suffit à casser la trace.",
       size=14, italic=True, color="#475569")
