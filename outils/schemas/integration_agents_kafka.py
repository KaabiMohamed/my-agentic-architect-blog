"""Un agent de disruption dans une architecture Kafka : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Agent de disruption dans une architecture Kafka", 1400, 1100,
                 name="Agents et Kafka")

# Systèmes existants
c4.groupe(d, "legacy", 15, 100, 175, 430, "Systèmes existants")
c4.systeme(d, "ems", 30, 140, "Flight ops", "statuts de vol sur TIBCO EMS", externe=True, w=150, h=105, size=14)
c4.systeme(d, "mq", 30, 270, "Réservations", "dossiers sur IBM MQ", externe=True, w=150, h=105, size=14)
c4.systeme(d, "batch", 30, 400, "Batch PNR", "fichiers nocturnes", externe=True, w=150, h=105, size=14)

# Anti-corruption layer
c4.groupe(d, "acl", 330, 100, 200, 430, "Anti-corruption layer")
c4.container(d, "connect", 345, 140, "Kafka Connect", "Kafka Connect",
             "connecteurs source MQ, JMS, fichiers ; mapping vers le modèle canonique", w=170, h=150, size=14)
c4.container(d, "fanout", 345, 400, "Disruption fan-out", "application", "vol → PNR concernés",
             w=170, h=105, size=14)

# Kafka
c4.frontiere(d, "kafka", 630, 70, 250, 750, "Kafka")
c4.container(d, "sr", 645, 105, "Schema Registry", "application", "Avro + doc · FULL_TRANSITIVE", w=220, h=95, size=14)
c4.base(d, "t1", 645, 215, "flight.status.v1", "Kafka", "key = flightId", w=220, h=105, size=14)
c4.base(d, "t2", 645, 335, "booking.disrupted.v1", "Kafka", "key = pnr", w=220, h=105, size=14)
c4.base(d, "dlt", 645, 455, "booking.disrupted.v1.dlt", "Kafka", "messages non traitables", w=220, h=105, size=13)
c4.base(d, "t4", 645, 575, "agent.decision.v1", "Kafka", "audit · key = pnr", w=220, h=105, size=14)
c4.base(d, "t3", 645, 695, "rebooking.proposed.v1", "Kafka", "key = pnr", w=220, h=105, size=14)

# Disruption agent
c4.frontiere(d, "agent", 1000, 70, 390, 730, "Disruption agent")
c4.container(d, "gw", 1015, 110, "Model gateway", "application", "quotas · budget", w=170, h=95, size=14)
c4.container(d, "mcp", 1205, 110, "MCP server", "application", "PNR, search, reprice", w=170, h=95, size=14)
c4.container(d, "worker", 1015, 335, "Agent worker", "application", "consumer group disruption-agent",
             agent=True, w=360, h=90)
c4.base(d, "pg", 1015, 480, "Postgres", "PostgreSQL", "dedup, décisions, outbox", w=200, h=140, size=14)
c4.container(d, "relais", 1015, 670, "Relais CDC", "application", "publie l'outbox", w=200, h=95, size=14)

# Voyageur et exécution
c4.personne(d, "voy", 345, 887, "Voyageur", w=180, h=70)
c4.container(d, "app", 645, 880, "App voyageur", "application", "approval", w=220, h=85, size=14)
c4.container(d, "orch", 1015, 880, "Orchestrator", "Temporal", "saga", w=200, h=85, size=14)

# Legacy -> Kafka
c4.relation(d, "r-ems", "connect", "ems", "consomme", "JMS", exit=(0, (180 - 140) / 150),
            entry=(1, (180 - 140) / 105), pos=(205, 158, 110))
c4.relation(d, "r-mq", "connect", "mq", "consomme\n", "IBM MQ", exit=(0, (225 - 140) / 150),
            entry=(1, 0.5), points=[(265, 225), (265, 322.5)], pos=(198, 284, 70))
c4.relation(d, "r-batch", "connect", "batch", "lit les fichiers", exit=(0, (270 - 140) / 150),
            entry=(1, 0.5), points=[(300, 270), (300, 452.5)], pos=(196, 430, 110))
c4.relation(d, "r-c-t1", "connect", "t1", "publie les\nstatuts de vol\n", "Kafka", exit=(1, (250 - 140) / 150),
            entry=(0, (250 - 215) / 105), pos=(538, 182, 100))
c4.relation(d, "r-f-t1", "fanout", "t1", "consomme\n", "Kafka", exit=(0.5, 0), entry=(0, (295 - 215) / 105),
            points=[(430, 340), (590, 340), (590, 295)], pos=(442, 300, 80))
c4.relation(d, "r-f-t2", "fanout", "t2", "publie un\névénement\npar PNR", "Kafka", exit=(1, (425 - 400) / 105),
            entry=(0, (425 - 335) / 105), pos=(538, 430, 95))

# Agent
c4.relation(d, "r-w-t2", "worker", "t2", "consomme", "Kafka", exit=(0, (370 - 335) / 90),
            entry=(1, (370 - 335) / 105), pos=(895, 345, 100))
c4.relation(d, "r-w-dlt", "worker", "dlt", "publie\nles échecs\n", "Kafka", exit=(0, 0.85),
            entry=(1, 0.5), points=[(975, 411.5), (975, 507.5)], pos=(886, 432, 90))
c4.relation(d, "r-w-gw", "worker", "gw", "appelle le\nmodèle", exit=(0.2, 0), entry=(0.5, 1), pos=(1100, 248, 100))
c4.relation(d, "r-w-mcp", "worker", "mcp", "lit PNR,\nreprice", "MCP", exit=(0.8, 0), entry=(0.5, 1),
            pos=(1205, 248, 90))
c4.relation(d, "r-w-pg", "worker", "pg", "écrit dédup,\ndécision et outbox", "SQL", exit=(0.3, 1), entry=(0.5, 0),
            pos=(1125, 433, 170))
c4.relation(d, "r-r-pg", "relais", "pg", "lit l'outbox", "CDC", reponse=True, exit=(0.5, 0), entry=(0.5, 1),
            pos=(1125, 634, 150))
c4.relation(d, "r-r-t4", "relais", "t4", "publie la\ndécision\n", "Kafka", exit=(0, 0.25),
            entry=(1, (694 - 575) / 105), pos=(890, 632, 100))
c4.relation(d, "r-r-t3", "relais", "t3", "publie la\nproposition\n", "Kafka", exit=(0, 0.7),
            entry=(1, (736.5 - 695) / 105), pos=(890, 742, 100))

# Voyageur
c4.relation(d, "r-a-t3", "app", "t3", "consomme la\nproposition", "Kafka", exit=(0.5, 0), entry=(0.5, 1),
            pos=(765, 830, 125))
c4.relation(d, "r-v-a", "voy", "app", "approuve", exit=(1, 0.5), entry=(0, 0.5), pos=(540, 898, 90))
c4.relation(d, "r-a-o", "app", "orch", "envoie l'approval\n", "signal Temporal", exit=(1, 0.5), entry=(0, 0.5),
            pos=(876, 880, 135))

d.text("note", 15, 985, 1370, 50,
       "Kafka transporte des faits ; l'agent consomme, décide et publie une proposition par l'outbox.\n"
       "L'écriture engageante (rebooking) passe par l'approval du voyageur, puis par l'orchestrator, jamais par l'agent seul.",
       size=14, italic=True, color="#475569")
c4.legende(d, 15, 1050, largeur_case=150)
