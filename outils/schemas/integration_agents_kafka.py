from schemas import Diagram

d = Diagram("Un agent de disruption dans une architecture Kafka", 1160, 700, name="Agents et Kafka")

# Colonnes
d.frame("legacy", 20, 385, 190, 235, "Systèmes existants", kind="zone")
d.frame("acl", 225, 75, 225, 545, "Anti-corruption layer", kind="zone")
d.frame("kafka", 470, 75, 270, 545, "Kafka", kind="systeme")
d.frame("agent", 775, 75, 365, 545, "Disruption agent", kind="zone")

# Systèmes existants
d.box("ems", 35, 420, 160, 50, "Flight ops", kind="externe", size=14, sub="TIBCO EMS")
d.box("mq", 35, 485, 160, 50, "Réservations", kind="externe", size=14, sub="IBM MQ")
d.box("batch", 35, 550, 160, 50, "Batch PNR", kind="externe", size=14, sub="fichiers nocturnes")

# ACL
d.box("fanout", 240, 175, 195, 56, "Disruption fan-out", kind="service", size=14, sub="vol → PNR concernés")
d.box("connect", 240, 400, 195, 210, "Kafka Connect", kind="service", size=14,
      sub="connecteurs source\nMQ, JMS, fichiers\nmapping vers\nle modèle canonique")

# Kafka
d.box("sr", 485, 108, 240, 48, "Schema Registry", kind="note", size=14, sub="Avro + doc · FULL_TRANSITIVE")
d.box("t2", 485, 175, 240, 56, "booking.disrupted.v1", kind="donnees", size=14, sub="key = pnr")
d.box("dlt", 485, 255, 240, 46, "booking.disrupted.v1.dlt", kind="risque", size=13)
d.box("t4", 485, 330, 240, 56, "agent.decision.v1", kind="donnees", size=14, sub="audit · key = pnr")
d.box("t3", 485, 415, 240, 56, "rebooking.proposed.v1", kind="donnees", size=14, sub="key = pnr")
d.box("t1", 485, 535, 240, 56, "flight.status.v1", kind="donnees", size=14, sub="key = flightId")

# Agent
d.box("worker", 795, 175, 325, 56, "Agent worker", kind="agent", size=15, sub="consumer group disruption-agent")
d.box("gw", 970, 265, 150, 56, "Model gateway", kind="service", size=14, sub="quotas · budget")
d.box("mcp", 970, 345, 150, 56, "MCP server", kind="outil", size=14, sub="PNR, search, reprice")
d.box("pg", 795, 330, 150, 140, "Postgres", kind="donnees", shape="cylinder", size=14,
      sub="dedup\ndécisions\noutbox → CDC")
d.box("app", 795, 530, 150, 60, "Voyageur", kind="humain", size=14, sub="app · approval")
d.box("orch", 970, 530, 150, 60, "Orchestrator", kind="agent", size=14, sub="Temporal · saga")

# Flux legacy -> Kafka
for b in ("ems", "mq", "batch"):
    d.edge(f"e-{b}", b, "connect", exit=(1, 0.5), entry=(0, (d.boxes[b].cy - 400) / 210))
d.edge("e-c-t1", "connect", "t1", exit=(1, (552 - 400) / 210), entry=(0, (552 - 535) / 56))
d.edge("e-t1-f", "t1", "fanout", "consomme", exit=(0, 0.8), entry=(0.5, 1),
       points=[(458, 579.8), (458, 330), (337.5, 330)], at=0.5)
d.edge("e-f-t2", "fanout", "t2", exit=(1, 0.5), entry=(0, 0.5))

# Agent
d.edge("e-t2-w", "t2", "worker", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-w-dlt", "worker", "dlt", exit=(0, 0.85), entry=(1, 0.5), points=[(760, 222.6), (760, 278)])
d.edge("e-w-pg", "worker", "pg", exit=(0.231, 1), entry=(0.5, 0))
d.edge("e-w-gw", "worker", "gw", exit=(0.769, 1), entry=(0.5, 0))
d.edge("e-w-mcp", "worker", "mcp", exit=(1, 0.5), entry=(1, 0.5), points=[(1132, 203), (1132, 373)])
d.edge("e-pg-t4", "pg", "t4", exit=(0, 0.2), entry=(1, 0.5))
d.edge("e-pg-t3", "pg", "t3", exit=(0, 0.807), entry=(1, 0.5))
d.edge("e-t3-app", "t3", "app", exit=(1, 0.8), entry=(0, 0.5), points=[(760, 459.8), (760, 560)])
d.edge("e-app-orch", "app", "orch", exit=(1, 0.5), entry=(0, 0.5), color="#db2777")

d.text("note", 20, 640, 1120, 50,
       "Kafka transporte des faits ; l'agent consomme, décide et publie une proposition par l'outbox.\n"
       "L'écriture engageante (rebooking) passe par l'approval du voyageur, puis par l'orchestrator, jamais par l'agent seul.",
       size=14, italic=True, color="#475569")
